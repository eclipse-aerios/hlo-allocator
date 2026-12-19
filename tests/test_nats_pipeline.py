"""Offline DA -> Allocator -> Deployment Engine checks with real JetStream publish/ack."""
import asyncio
import os
import runpy
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, call, patch

from google.protobuf import descriptor_pool, message_factory
from google.protobuf.message import DecodeError
from nats.aio.client import Client
from nats.aio.msg import Msg
from nats.errors import ConnectionClosedError, NoServersError, TimeoutError as NatsTimeout
from nats.js import JetStreamContext
from nats.js.api import AckPolicy, DeliverPolicy, RetentionPolicy, StorageType, StreamConfig
from nats.js.errors import NotFoundError, ServiceUnavailableError

from test_helm_allocation import ALLOCATOR, MODELS, requirement
from test_helm_patch import UPDATING, assigned_update
from test_shared_contracts import ROOT, generated_descriptor

ENV = dict(CONSUMER_TOPIC="data2allocator", PRODUCER_TOPIC="allocator2deployment",
           STREAM_NAME="HLO", STREAM_SUBJECTS="fe2data,data2allocator,allocator2deployment",
           BOOTSTRAP_SERVERS="nats://offline.invalid:4222")
with patch.dict(os.environ, ENV), patch.object(sys, "path", [str(ROOT / "src"), *sys.path]), \
        patch.dict(sys.modules, {"app.utils.log": SimpleNamespace(get_app_logger=Mock())}):
    sample = runpy.run_path(str(ROOT / "src/app/publish-data-aggregator-msg.py"))
    from app import loop
    from app.utils import nats_client, output2deployment

DA = ROOT.parent / "hlo-data-aggregator/tests"
DE = ROOT.parent / "hlo-deployment-engine/src/app/app_models/protobuf/generated"


class AllocatorTransportTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.broker = self.enterContext(patch.object(output2deployment, "CBClient")).return_value
        self.broker.query_entity.return_value = {"serviceComponentStatus": UPDATING}
        self.consumer = Mock(spec=Client)
        self.js = Mock(spec=JetStreamContext)
        self.consumer.jetstream.return_value = self.js
        self.js.stream_info.side_effect = NotFoundError()
        self.fetch = self.js.pull_subscribe.return_value.fetch
        self.producer = Client()
        self.producer.request = AsyncMock(return_value=Msg(self.producer, data=b'{"stream":"HLO","seq":1}'))
        self.producer.drain = AsyncMock()
        self.connect = self.enterContext(patch.object(loop.nats, "connect"))
        self.connect.side_effect = lambda **kw: self.consumer if kw["name"] == "python-consumer" else self.producer
        config = StreamConfig(name="HLO", subjects=["allocator2deployment"])
        self.enterContext(patch.object(JetStreamContext, "stream_info", return_value=SimpleNamespace(config=config)))
        self.wire = ALLOCATOR.HLOAllocatorInput(service_component_requirements=[assigned_update()]).SerializeToString()

    def incoming(self, wire=None, reply="ack.1"):
        return Msg(self.consumer, subject="data2allocator", reply=reply,
                   data=self.wire if wire is None else wire)

    async def consume(self, *messages):
        self.fetch.side_effect = [NatsTimeout(), *[[msg] for msg in messages], asyncio.CancelledError()]
        await loop._consume_forever()

    async def test_durable_consumer_repeated_update_and_ack_order(self):
        events = Mock()
        events.attach_mock(self.producer.request, "publish")
        events.attach_mock(self.consumer.publish, "ack")
        with self.assertRaises(asyncio.CancelledError):
            await self.consume(self.incoming(), self.incoming(reply="ack.2"))
        stream = self.js.add_stream.await_args.args[0]
        self.assertEqual((stream.name, stream.storage, stream.retention),
                         ("HLO", StorageType.FILE, RetentionPolicy.WORK_QUEUE))
        self.assertCountEqual(stream.subjects, ENV["STREAM_SUBJECTS"].split(","))
        sub = self.js.pull_subscribe.await_args
        self.assertEqual(sub.args, ("data2allocator",))
        self.assertEqual(sub.kwargs["durable"], "data2allocator-consumer")
        self.assertEqual(sub.kwargs["stream"], "HLO")
        self.assertEqual(sub.kwargs["config"].ack_policy, AckPolicy.EXPLICIT)
        self.assertEqual(sub.kwargs["config"].deliver_policy, DeliverPolicy.ALL)
        self.assertEqual([evt[0] for evt in events.mock_calls], ["publish", "ack", "publish", "ack"])
        self.assertEqual(self.consumer.publish.await_args_list, [call("ack.1"), call("ack.2")])
        first, second = self.producer.request.await_args_list
        self.assertEqual(first, second)
        self.assertEqual(first.args[0], "allocator2deployment")
        self.assertNotIn("Nats-Msg-Id", first.kwargs.get("headers") or {})
        self.assertEqual(self.broker.query_entity.call_count, 2)
        self.consumer.drain.assert_awaited_once()
        self.assertEqual(self.producer.drain.await_count, 2)

    async def test_connection_failure_restarts_then_cancellation_drains(self):
        self.connect.side_effect = [NoServersError(), self.consumer]
        self.fetch.side_effect = asyncio.CancelledError()
        with patch.object(asyncio, "sleep", side_effect=[None, asyncio.CancelledError()]) as sleep:
            with self.assertRaises(asyncio.CancelledError):
                await loop.run()
        sleep.assert_awaited_once_with(1)
        self.consumer.drain.assert_awaited_once()

    async def test_malformed_input_preserves_original_error(self):
        with self.assertRaises(DecodeError):
            await self.consume(self.incoming(b"\x0a\x05x"))
        self.broker.query_entity.assert_not_called()
        self.producer.request.assert_not_awaited()
        self.consumer.publish.assert_not_awaited()
        self.consumer.drain.assert_awaited_once()

    async def test_failed_producer_connect_does_not_confirm_delivery(self):
        self.connect.side_effect = [self.consumer, NoServersError()]
        with self.assertRaises(NoServersError):
            await self.consume(self.incoming())
        self.consumer.publish.assert_not_awaited()
        self.producer.request.assert_not_awaited()

    async def test_publication_timeout_and_server_rejection_leave_input_unacked(self):
        error = Msg(self.producer, data=b'{"error":{"code":503,"description":"storage unavailable"}}')
        self.producer.request.side_effect = [NatsTimeout(), error]
        for failure in (NatsTimeout, ServiceUnavailableError):
            with self.subTest(failure=failure), self.assertRaises(failure):
                await self.consume(self.incoming())
        self.consumer.publish.assert_not_awaited()
        self.assertEqual(self.producer.drain.await_count, 2)

    async def test_ack_failure_does_not_publish_twice_in_one_attempt(self):
        self.consumer.publish.side_effect = ConnectionClosedError()
        with self.assertRaises(ConnectionClosedError):
            await self.consume(self.incoming())
        self.producer.request.assert_awaited_once()
        self.consumer.drain.assert_awaited_once()

    async def test_sample_sender_publishes_requirements_on_input_subject(self):
        with patch.object(JetStreamContext, "update_stream") as update:
            await sample["send_message"]()
        update.assert_awaited_once()
        self.assertIn("data2allocator", update.await_args.args[0].subjects)
        subject, wire = self.producer.request.await_args.args
        self.assertEqual(subject, "data2allocator")
        self.assertEqual(len(nats_client.parse_from_bytes(wire).service_component_requirements), 2)
        self.producer.drain.assert_awaited_once()

    async def test_legacy_create_selects_first_candidate_and_keeps_requirements(self):
        item = requirement("")
        component = item.service_component_definition
        component.ClearField("namespace")
        component.ClearField("timeout")
        component.image = "busybox:1.36"
        self.broker.query_entity.return_value = {"serviceComponentStatus": MODELS.ServiceComponentStatusEnum.STARTING}
        await nats_client.produce_message([item])
        wire = self.producer.request.await_args.args[1]
        output = ALLOCATOR.HLODeploymentEngineOutput.FromString(wire)
        component.infrastructure_element.CopyFrom(item.infrastructure_element_candidates[0])
        self.assertEqual(output.service_component_allocations[0].new_allocated_service_component, component)

    @unittest.skipUnless(DA.is_dir() and DE.is_dir(), "Requires sibling DA and Deployment Engine contracts")
    async def test_real_da_create_and_mixed_patch_reach_deployment_engine(self):
        # The DA and Allocator define overlapping protobuf names. Use a child
        # interpreter for the real DA serializer and a private pool for DE.
        script = """
import sys
sys.path.insert(0, sys.argv[1])
from test_helm_deployment import MODELS, NGSI, NATS, candidate, component
from test_helm_patch import updating
from test_native_patch import native_update, SERVICE
create = component(infrastructureElementRequirements=MODELS.InfrastructureElementRequirements(
    id='req', infrastructureElement=[candidate('docker', 'Docker'), candidate('first'), candidate('second')]))
updates = [updating(), native_update('Docker', id=SERVICE + ':Component:docker', containerType=None),
           native_update('Kubernetes', id=SERVICE + ':Component:k8s')]
for records in ([create], updates):
    requirements = [NGSI.create_service_component_requirement(c) for c in records]
    print(NATS.serialize_to_bytes(NATS.create_hloallocator_output(requirements)).hex())
"""
        lines = subprocess.check_output([sys.executable, "-B", "-c", script, str(DA)], text=True).splitlines()
        create, update = map(bytes.fromhex, lines)
        pool = descriptor_pool.DescriptorPool()
        for module in ("hlo", "deployment_engine"):
            pool.Add(generated_descriptor(DE / (module + "_pb2.py")))
        reader = message_factory.GetMessageClass(pool.FindMessageTypeByName("HLODeploymentEngineInput"))
        self.broker.query_entity.side_effect = [
            {"serviceComponentStatus": state}
            for state in [MODELS.ServiceComponentStatusEnum.STARTING, UPDATING, UPDATING, UPDATING]]
        with self.assertRaises(asyncio.CancelledError):
            await self.consume(self.incoming(create), self.incoming(update, "ack.2"))
        created, updated = [reader.FromString(req.args[1]).service_component_allocations
                            for req in self.producer.request.await_args_list]
        self.assertEqual(created[0].new_allocated_service_component.infrastructure_element.hostname, "first")
        source = nats_client.parse_from_bytes(update).service_component_requirements
        self.assertEqual(len(updated), 3)
        self.assertEqual(len(source), 3)
        for before, after in zip(source, updated):
            self.assertFalse(before.infrastructure_element_candidates)
            self.assertFalse(after.HasField("old_allocated_infrastructure_element"))
            self.assertEqual(after.new_allocated_service_component.SerializeToString(),
                             before.service_component_definition.SerializeToString())
        helm, docker, k8s = [x.new_allocated_service_component for x in updated]
        self.assertEqual((helm.containerType, helm.namespace, helm.timeout), ("HelmChart", "workloads", "120"))
        for component, backend in ((docker, "Docker"), (k8s, "Kubernetes")):
            self.assertEqual(component.infrastructure_element.container_technology, backend)
            self.assertEqual([arg.value for arg in component.cliArgs], ["one", "two"])
            self.assertEqual(component.envVars[1].value, "ordinary string")

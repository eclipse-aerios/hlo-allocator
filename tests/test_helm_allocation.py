"""Exercise the unchanged allocator with real protobufs and an offline broker."""
import importlib.util
import logging
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

from test_shared_contracts import ENVELOPES, HLO, MODELS


ROOT = Path(__file__).resolve().parents[1]
ALLOCATOR = ENVELOPES["allocator_pb2"]


def load_allocator():
    modules = {name: types.ModuleType(name) for name in (
        "app", "app.app_models", "app.app_models.py_files", "app.utils",
        "app.utils.log", "app.api_clients", "app.api_clients.cb_client",
    )}
    modules["app.app_models.py_files"].allocator_pb2 = ALLOCATOR
    modules["app.app_models.py_files"].hlo_pb2 = HLO
    modules["app.app_models"].aeros_continuum = MODELS
    modules["app.utils.log"].get_app_logger = lambda: logging.getLogger(__name__)
    modules["app.api_clients.cb_client"].CBClient = MagicMock()
    spec = importlib.util.spec_from_file_location(
        "helm_test_allocator", ROOT / "src/app/utils/output2deployment.py")
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


OUTPUT = load_allocator()


def requirement(kind="HelmChart"):
    item = ALLOCATOR.ServiceComponentRequirement()
    component = item.service_component_definition
    component.id = "urn:ngsi-ld:Service:demo:Component:web"
    component.service.id = "urn:ngsi-ld:Service:demo"
    component.image = "oci://registry.example/charts|nginx:18.1.0"
    component.containerType = kind
    component.namespace = "workloads"
    component.timeout = "120"
    component.envVars.add(key="VALUES", value='{"replicaCount":2}')
    component.is_private = True
    component.credentials.username = "reader"
    component.credentials.password = "secret"
    component.service_component_constraints.constraints["requiredRam"] = 128
    for name in ("first", "second"):
        candidate = item.infrastructure_element_candidates.add()
        candidate.id = f"urn:ngsi-ld:InfrastructureElement:{name}"
        candidate.hostname = name
        candidate.container_technology = "Kubernetes"
        candidate.domain.id = f"urn:ngsi-ld:Domain:{name}"
        candidate.low_level_orchestrator.id = f"urn:ngsi-ld:LowLevelOrchestrator:{name}"
    return item


class HelmAllocatorTests(unittest.TestCase):
    def setUp(self):
        self.client = patch.object(OUTPUT, "CBClient").start().return_value
        self.addCleanup(patch.stopall)
        self.client.query_entity.return_value = {
            "serviceComponentStatus": MODELS.ServiceComponentStatusEnum.STARTING}

    def test_first_candidate_selected_without_changing_helm_metadata(self):
        item = requirement()
        expected = HLO.ServiceComponent()
        expected.CopyFrom(item.service_component_definition)
        expected.infrastructure_element.CopyFrom(item.infrastructure_element_candidates[0])
        result = OUTPUT.get_service_allocation(item)
        self.assertEqual(result.new_allocated_service_component, expected)

    def test_explicitly_selected_ie_is_not_replaced(self):
        item = requirement()
        item.service_component_definition.infrastructure_element.CopyFrom(
            item.infrastructure_element_candidates[1])
        expected = item.service_component_definition.SerializeToString()
        result = OUTPUT.get_service_allocation(item)
        self.assertEqual(result.new_allocated_service_component.SerializeToString(), expected)

    def test_image_and_helm_components_keep_order_and_legacy_fields(self):
        helm, image = requirement(), requirement("Docker")
        image.service_component_definition.image = "nginx:1.25"
        image.service_component_definition.isJob = True
        image.service_component_definition.exposePorts = True
        image.service_component_definition.ports.add(number=8080, protocol=HLO.UDP)
        image.service_component_definition.envVars.add(key="MODE", value="production")
        result = OUTPUT.create_service_component_allocation([helm, image])
        restored = ALLOCATOR.HLODeploymentEngineOutput.FromString(result.SerializeToString())
        for allocation, source in zip(restored.service_component_allocations, (helm, image)):
            self.assertEqual(allocation.new_allocated_service_component,
                             source.service_component_definition)
        self.assertTrue(restored.service_component_allocations[1].new_allocated_service_component.isJob)
        self.assertEqual(restored.service_component_allocations[1].new_allocated_service_component.ports[0].protocol,
                         HLO.UDP)

    def test_removal_forwards_selected_ie_without_candidates(self):
        item = requirement()
        item.service_component_definition.infrastructure_element.CopyFrom(
            item.infrastructure_element_candidates[1])
        del item.infrastructure_element_candidates[:]
        expected = item.service_component_definition.SerializeToString()
        self.client.query_entity.return_value = {
            "serviceComponentStatus": MODELS.ServiceComponentStatusEnum.REMOVING}
        result = OUTPUT.get_service_allocation(item)
        self.assertEqual(result.new_allocated_service_component.SerializeToString(), expected)


if __name__ == "__main__":
    unittest.main()

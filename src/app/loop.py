# Copyright 2024 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

'''
    Component runtime Control
    Subscribe to NATS and wait for events from HLO_DATA_AGGREGATOR....
'''
import asyncio

import nats
from nats.errors import TimeoutError as NatsTimeoutError
from nats.js.api import AckPolicy, ConsumerConfig, DeliverPolicy, \
    RetentionPolicy, StorageType, StreamConfig
from nats.js.errors import NotFoundError

from app.config import consumer_config, CONSUMER_TOPIC, STREAM_NAME, \
    STREAM_SUBJECTS
from app.utils.log import get_app_logger
from app.utils.nats_client import parse_from_bytes, produce_message

logger = get_app_logger()


async def _ensure_stream(js) -> None:
    '''
    Make sure the stream exists and covers CONSUMER_TOPIC (idempotent).
    '''
    subjects = list(STREAM_SUBJECTS)
    if CONSUMER_TOPIC and CONSUMER_TOPIC not in subjects:
        subjects.append(CONSUMER_TOPIC)

    try:
        info = await js.stream_info(STREAM_NAME)
    except NotFoundError:
        await js.add_stream(
            StreamConfig(
                name=STREAM_NAME,
                subjects=subjects,
                retention=RetentionPolicy.WORK_QUEUE,
                storage=StorageType.FILE,
            ))
        logger.info("NATS stream %s created with subjects %s", STREAM_NAME,
                    subjects)
        return

    existing = list(info.config.subjects or [])
    if CONSUMER_TOPIC and CONSUMER_TOPIC not in existing:
        info.config.subjects = existing + [CONSUMER_TOPIC]
        await js.update_stream(info.config)
        logger.info("NATS stream %s updated to include subject %s",
                    STREAM_NAME, CONSUMER_TOPIC)


async def run():
    '''
        Staying on a loop and awaiting NATS messages
        Messages should be binary formated and modeled according to protobuf models in gitlab:
          https://gitlab.aeros-project.eu/wp3/t3.3/specs
    '''
    while True:
        try:
            await _consume_forever()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception(
                "NATS consumer loop crashed; restarting consumer")
            await asyncio.sleep(1)


async def _on_error(ex: Exception) -> None:
    logger.error("NATS client error: %s", ex)


async def _on_disconnected() -> None:
    logger.warning("NATS client disconnected")


async def _on_reconnected() -> None:
    logger.info("NATS client reconnected")


async def _consume_forever():
    nc = await nats.connect(
        servers=consumer_config['bootstrap.servers'],
        name=consumer_config['client.id'],
        connect_timeout=consumer_config['connect.timeout'],
        max_reconnect_attempts=consumer_config['max.reconnect.attempts'],
        error_cb=_on_error,
        disconnected_cb=_on_disconnected,
        reconnected_cb=_on_reconnected,
    )

    try:
        js = nc.jetstream()
        await _ensure_stream(js)

        # NATS JetStream durable consumers are scoped to the stream, not
        # the subject, unlike Kafka's group.id (which is scoped per topic).
        # Derive the durable name from the subject itself so each service's
        # consumer on the shared HLO stream stays independent, with no
        # separate GROUP_ID knob needed.
        durable = f"{CONSUMER_TOPIC}-consumer"

        sub = await js.pull_subscribe(
            CONSUMER_TOPIC,
            durable=durable,
            stream=STREAM_NAME,
            config=ConsumerConfig(deliver_policy=DeliverPolicy.ALL,
                                  ack_policy=AckPolicy.EXPLICIT),
        )
        logger.info(
            "NATS consumer started and subscribed to subject %s",
            CONSUMER_TOPIC,
        )

        while True:
            try:
                msgs = await sub.fetch(1, timeout=1)
            except NatsTimeoutError:
                continue

            for msg in msgs:
                # Process the message
                event_data = msg.data  #.decode('utf-8')
                logger.info('Message received: %s', event_data)

                #  Parse protobuf msg and get Service Id
                input_protbuf_msg = parse_from_bytes(event_data)
                # logger.info("Deserialize input from NATS: %s", input_protbuf_msg)

                logger.info("INPUT RECEIVED FROM DATA-AGGREGATOR - CREATING NON AI SUPPORTED OUTPUT ")
                logger.info("PLEASE MAKE AN AI SELECTION AMONG SERVICE COMPONENTS CANDIDATE IEs")

                # msg_2_deployment = create_service_component_allocation(input_protbuf_msg.service_component_requirements)
                await produce_message(input_protbuf_msg.service_component_requirements)

                # count = 0
                # for scomp_req in protbuf_msg.service_component_requirements:
                #     count+=1
                #     logger.info("Service component%s: %s",count, scomp_req)

                await msg.ack()
    except KeyboardInterrupt:
        pass
    except Exception as ex:
        logger.error(ex.with_traceback())
    finally:
        # Close the consumer
        logger.info("Closing NATS consumer")
        await nc.drain()

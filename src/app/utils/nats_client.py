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
    Protobuf and message-broker related functions.

    The broker is NATS JetStream; this replaces the previous RedPanda/Kafka
    implementation. Function names mirror it (produce_message,
    produce_binary_message, serialize_to_bytes, parse_from_bytes) so callers
    only need to update the import.
'''
from typing import List

import asyncio

import nats
from nats.errors import Error as NatsError
from nats.js.api import RetentionPolicy, StorageType, StreamConfig
from nats.js.errors import NotFoundError

from app.config import (PRODUCER_TOPIC, STREAM_NAME, STREAM_SUBJECTS,
                        producer_config)
from app.utils.log import get_app_logger
# from app.app_models.py_files import data_aggregator_pb2 as aggregator
from app.app_models.py_files  import allocator_pb2 as allocator
# from app.app_models.py_files import hlo_pb2 as hlo
from app.app_models import aeros_continuum as aeros_c
from app.utils.output2deployment import create_service_component_allocation

logger = get_app_logger()

###################################################
############ aerOS Pydantic to Protobuf  ##########


# def get_proto_ports(payload: List[aeros_c.NetworkPort]) -> List[hlo.Port]:
#     """
#         get protobuf NetworkPorts
#     """
#     ports: List[hlo.Port] = []
#     for p in payload:
#         port = hlo.Port(number=p.portNumber)
#         ports.append(port)
#     return ports


# def get_proto_service(payload: aeros_c.Service) -> hlo.Service:
#     """
#         get protobuf Service
#     """
#     service_proto = hlo.Service()
#     service_proto.id = payload['id']
#     return service_proto


# def get_service_component_constraints(
#     payload: aeros_c.InfrastructureElementRequirements
# ) -> hlo.ServiceComponentConstraints:
#     """
#         get protobuf ServiceComponentConstraints
#     """
#     service_component_constraints = hlo.ServiceComponentConstraints()
#     # If IE is selected leave constraints out and get it from th continuum model
#     if not payload.infrastructureElement:
#         if payload.requiredCpuUsage:
#             service_component_constraints.constraints['requiredCpuUsage'] = payload.requiredCpuUsage
#         if payload.requiredRam:
#             service_component_constraints.constraints['requiredRam'] = payload.requiredRam
#         # Protobuf message ServiceComponentConstraints needs adaptation NOT map<string, float>
#         # if payload.cpuArchitecture:
#         #     constraints['cpuArchitecture'] = payload.cpuArchitecture
#         # if payload.realTimeCapable:
#         #     constraints['realTimeCapable'] = payload.realTimeCapable
#         # if payload.area:
#         #     constraints['area'] = payload.area
#     # service_component_constraints.extend(constraints)
#     # return constraints
#     # print(service_component_constraints)
#     return service_component_constraints


# def get_proto_domain(payload: aeros_c.Domain) -> hlo.Domain:
#     """
#         get protobuf domain
#     """
#     domain_proto = hlo.Domain()
#     domain_proto.id = payload.id
#     return domain_proto


# def get_proto_llo(
#         payload: aeros_c.LowLevelOrchestrator) -> hlo.LowLevelOrchestrator:
#     """
#         get protobuf LLO
#     """
#     llo_proto = hlo.LowLevelOrchestrator()
#     llo_proto.id = payload.id
#     llo_proto.orchestration_type = payload.orchestrationType
#     llo_proto.domain.id = get_proto_domain(payload.domain).id
#     return llo_proto


# def get_protobuf_ie(
#         payload: aeros_c.InfrastructureElement) -> hlo.InfrastructureElement:
#     """
#         get protobuf ie
#     """
#     ie_proto = hlo.InfrastructureElement()
#     ie_proto.id = payload.id
#     ie_proto.total_ram = payload.ramCapacity
#     ie_proto.cpu_cores = payload.cpuCores
#     ie_proto.avg_power_consumption = payload.avgPowerConsumption
#     ie_proto.real_time_capable = payload.realTimeCapable
#     ie_proto.current_ram = payload.currentCpuUsage
#     ie_proto.current_cpu_usage = payload.currentCpuUsage
#     ie_proto.current_power_consumption = payload.currentPowerConsumption
#     ie_proto.domain.id=get_proto_domain(payload.domain).id
#     ie_proto.low_level_orchestrator.MergeFrom(get_proto_llo(payload.lowLevelOrchestrator))
#     return ie_proto


# def get_service_components(
#         payload: aeros_c.ServiceComponent) -> hlo.ServiceComponent:
#     """
#         get protobuf service components
#     """
#     service_components_proto = hlo.ServiceComponent()
#     service_components_proto.id = payload.id
#     service_components_proto.image = payload.containerImage
#     service_components_proto.ports.extend(
#         get_proto_ports(payload=payload.networkPorts))
#     service_components_proto.service.id = payload.service # get_proto_service(payload=payload.service)
#     constraints = get_service_component_constraints(payload=payload.infrastructureElementRequirements)
#     if constraints:
#         service_components_proto.service_component_constraints.MergeFrom(constraints)
#     if payload.infrastructureElementRequirements.infrastructureElement:
#         selected_ie =get_protobuf_ie(payload=payload.infrastructureElementRequirements.
#                             infrastructureElement)
#         # print('new ie : ', new_ie)
#         service_components_proto.infrastructure_element.MergeFrom(selected_ie)

#         # service_components_proto.infrastructure_element.append(
#         # get_protobuf_ie(payload=payload.infrastructureElementRequirements.
#         #                 infrastructureElement))
#     return service_components_proto


# def get_service_component_requirement(
#     payload: aeros_c.ServiceComponentRequirement
# ) -> aggregator.ServiceComponentRequirement:
#     """
#         get protobuf Service Component Requirments
#     """
#     scomponent_r = aggregator.ServiceComponentRequirement()
#     scomponent = get_service_components(
#         payload=payload.service_component_definition)

#     scomponent_r.service_component_definition.CopyFrom(scomponent)
#     for item in payload.infrastructure_element_candidates:
#         ie_candidate = get_protobuf_ie(item)
#         scomponent_r.infrastructure_element_candidates.append(ie_candidate)
#     return scomponent_r


# def create_hloallocator_output(
#         payload: aeros_c.HLOAllocatorOutput) -> aggregator.HLOAllocatorOutput:
#     """
#         Create kafka protobuf message for HLO_ALLOCATOR
#     """
#     message = aggregator.HLOAllocatorOutput()
#     for item in payload:
#         # Create a new element in the repeated field
#         new_requirement = message.service_component_requirements.add()
#         # Populate the new element.
#         temp_requirement = get_service_component_requirement(payload=item)
#         #  use MergeFrom to copy its content.
#         new_requirement.MergeFrom(temp_requirement)

#     # message.extend(service_component_requirements)

#     return message


###################################################
############ BINARY PROTOBUF  #####################

def parse_from_bytes(data):
    '''
        Parse a received NATS protobuf message from binary to string
    '''
    data_input = allocator.HLOAllocatorInput()
    data_input.ParseFromString(data)
    return data_input



# def create_fake_feinput():
#     '''
#         For development, create input message
#     '''
#     message = aggregator.HLOFEInput()
#     message.service.id = "urn:ngsi-ld:Service:05"
#     return message


def serialize_to_bytes(data_output):
    '''
        Binary serialize a message to be sent to NATS as a protobuf message
    '''
    return data_output.SerializeToString()


# def parse_from_bytes(data):
#     '''
#         Parse received kafka protobuf message from binary to string
#     '''
#     feinput = aggregator.HLOFEInput()
#     feinput.ParseFromString(data)
#     return feinput


def on_delivery(err, msg) -> None:
    '''
     Callback kept for interface parity; NATS reports failures via
     exceptions on publish() instead of a delivery callback.
    '''
    if err is not None:
        logger.error('Delivery failed: %s', err)
    else:
        logger.info('Message delivered to %s', msg)


###################################################
############ NATS RELATED  ########################


async def _ensure_stream(js) -> None:
    '''
    Make sure the stream exists and covers PRODUCER_TOPIC (idempotent).
    '''
    subjects = list(STREAM_SUBJECTS)
    if PRODUCER_TOPIC and PRODUCER_TOPIC not in subjects:
        subjects.append(PRODUCER_TOPIC)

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
    if PRODUCER_TOPIC and PRODUCER_TOPIC not in existing:
        info.config.subjects = existing + [PRODUCER_TOPIC]
        await js.update_stream(info.config)
        logger.info("NATS stream %s updated to include subject %s",
                    STREAM_NAME, PRODUCER_TOPIC)


async def produce_binary_message(binary_payload) -> None:
    '''
    Deliver binary message to NATS JetStream
    '''
    logger.info('Binary message: %s', binary_payload)

    try:
        nc = await nats.connect(servers=producer_config['bootstrap.servers'],
                                name=producer_config['client.id'],
                                connect_timeout=producer_config['connect.timeout'])
        try:
            js = nc.jetstream()
            await _ensure_stream(js)
            ack = await js.publish(PRODUCER_TOPIC, binary_payload, timeout=5)
            logger.info('Message delivered to %s seq %s', PRODUCER_TOPIC,
                        ack.seq)
        finally:
            await nc.drain()
    except NatsError as e:
        logger.error('NATS Error: %s', e)


async def produce_message(payload2allocator) -> None:
    '''
    Deliver message to NATS JetStream
    '''
    message = create_service_component_allocation(payload=payload2allocator)
    logger.info('Protobuf Message: %s', message)
    protobuf_msg = serialize_to_bytes(message)
    logger.info('Binary message: %s', protobuf_msg)

    try:
        nc = await nats.connect(servers=producer_config['bootstrap.servers'],
                                name=producer_config['client.id'],
                                connect_timeout=producer_config['connect.timeout'])
        try:
            js = nc.jetstream()
            await _ensure_stream(js)
            ack = await js.publish(PRODUCER_TOPIC, protobuf_msg, timeout=5)
            logger.info('Message delivered to %s seq %s', PRODUCER_TOPIC,
                        ack.seq)
        finally:
            await nc.drain()
    except NatsError as e:
        logger.error('NATS Error: %s', e)


if __name__ == "__main__":
    asyncio.run(produce_message({'payload_key': 'payload'}))

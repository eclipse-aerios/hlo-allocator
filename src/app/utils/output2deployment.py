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

"""
 Create message to deployment engine
"""
from app.app_models.py_files import allocator_pb2 as allocator
from app.app_models.py_files import hlo_pb2 as hlo
from app.utils.log import get_app_logger
from app.api_clients.cb_client import CBClient
from app.app_models import aeros_continuum as aeros_C

logger = get_app_logger()


def get_service_allocation(payload):
    '''
    Create protobuf ServiceComponentAllocation object
    Fake implementation, in order to create protobuf objects.
    If IE is pre-selected, e.g. user in GUI, then we are already fine.
    If not just select the first candidate IE.
    Also we should take care of "old_allocated_infrastructure_element", how do we get this information in previous steps?
    '''
    old_allocated_infrastructure_element = {}

    # THis is what we have to create and return (protobuf object)
    scomponent_allocation = allocator.ServiceComponentAllocation()

    # The service component to be allocated
    new_allocated_service_component = payload.service_component_definition
    #  .... and its id (needed to get its status etc)
    scomponent_id = new_allocated_service_component.id

    # Now we need to get its status (aerOS continuum service component status, check aeros_continuum.py file)
    cb_client = CBClient()  # a client to Orion-CB
    jsonld_params = 'attrs=serviceComponentStatus&format=simplified'  # the ngsi-ld params for what we need
    scomponent_status_json = cb_client.query_entity(
        entity_id=scomponent_id, ngsild_params=jsonld_params)  # we ask for it
    scomponent_status = scomponent_status_json.get(
        "serviceComponentStatus")  # and we parse the value

    # NOW LETS CHECK Wjhats is the status of the service component that arrived:
    # A) When migrating due to OVERLOAD:
    # We need to set and propagate old_allocated_IE (which is the one from which service component is evicted now)
    if scomponent_status in [aeros_C.ServiceComponentStatusEnum.OVERLOAD]:
        logger.info("IN Allocator OVERLOAD")
        # So we get it from current IE and set it to old_ie
        old_allocated_infrastructure_element = payload.service_component_definition.infrastructure_element
        scomponent_allocation.old_allocated_infrastructure_element.MergeFrom(
            old_allocated_infrastructure_element)

    # B) When starting a new Allocation or selecting for a migration due to OVERLOAD
    # It is the time for AI select one IE from candidate IEs
    # Ofcourse (here fake implementation) pick a random one
    if scomponent_status in [aeros_C.ServiceComponentStatusEnum.STARTING]:
        logger.info("IN Allocator STARTING")
        # When we are here we SHOULD have received candidate IE list from data-aggregator, so we do not worry, we will be able to retrive at least one
        if not new_allocated_service_component.infrastructure_element.id:
            new_allocated_service_component.infrastructure_element.MergeFrom(
                payload.infrastructure_element_candidates[0])

    if scomponent_status in [aeros_C.ServiceComponentStatusEnum.OVERLOAD]:
        logger.info("IN Allocator OVERLOAD")
        # When we are here we SHOULD have received candidate IE list from data-aggregator, 
        # so we do not worry, we will be able to retrieve at least one, but in fact we select one!!
        for item in payload.infrastructure_element_candidates:
            if item.id == "urn:ngsi-ld:InfrastructureElement:cover1":
                new_allocated_service_component.infrastructure_element.MergeFrom(
                    item)

        # new_allocated_service_component.infrastructure_element.MergeFrom(
        #         payload.infrastructure_element_candidates[-1])

    # C) When terminating just pass the message
    # Allocator does not care about this case
    if scomponent_status in [aeros_C.ServiceComponentStatusEnum.REMOVING]:
        logger.info("IN Allocator REMOVING")

    # So finally return our allocation
    scomponent_allocation.new_allocated_service_component.MergeFrom(
        new_allocated_service_component)
    return scomponent_allocation


def create_service_component_allocation(payload):
    '''
    Create protobuf HLODeploymentEngineOutput object to propagate to deployment engine
    '''
    # Entrypoint:
    #    we received service component allocations (moore or equal to 1) for a service
    message = allocator.HLODeploymentEngineOutput()
    for item in payload:
        # Create a new element in the repeated field
        new_allocation = message.service_component_allocations.add()
        # Populate the new element.
        temp_allocation = get_service_allocation(payload=item)
        #  use MergeFrom to copy its content.
        new_allocation.MergeFrom(temp_allocation)
        # logger.info('MSG: %s', message)

    return message

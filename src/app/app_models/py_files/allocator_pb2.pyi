from . import hlo_pb2 as _hlo_pb2
from google.protobuf.internal import containers as _containers
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class HLOAllocatorInput(_message.Message):
    __slots__ = ["service_component_requirements"]
    SERVICE_COMPONENT_REQUIREMENTS_FIELD_NUMBER: _ClassVar[int]
    service_component_requirements: _containers.RepeatedCompositeFieldContainer[ServiceComponentRequirement]
    def __init__(self, service_component_requirements: _Optional[_Iterable[_Union[ServiceComponentRequirement, _Mapping]]] = ...) -> None: ...

class HLODeploymentEngineOutput(_message.Message):
    __slots__ = ["service_component_allocations"]
    SERVICE_COMPONENT_ALLOCATIONS_FIELD_NUMBER: _ClassVar[int]
    service_component_allocations: _containers.RepeatedCompositeFieldContainer[ServiceComponentAllocation]
    def __init__(self, service_component_allocations: _Optional[_Iterable[_Union[ServiceComponentAllocation, _Mapping]]] = ...) -> None: ...

class ServiceComponentAllocation(_message.Message):
    __slots__ = ["new_allocated_service_component", "old_allocated_infrastructure_element"]
    NEW_ALLOCATED_SERVICE_COMPONENT_FIELD_NUMBER: _ClassVar[int]
    OLD_ALLOCATED_INFRASTRUCTURE_ELEMENT_FIELD_NUMBER: _ClassVar[int]
    new_allocated_service_component: _hlo_pb2.ServiceComponent
    old_allocated_infrastructure_element: _hlo_pb2.InfrastructureElement
    def __init__(self, old_allocated_infrastructure_element: _Optional[_Union[_hlo_pb2.InfrastructureElement, _Mapping]] = ..., new_allocated_service_component: _Optional[_Union[_hlo_pb2.ServiceComponent, _Mapping]] = ...) -> None: ...

class ServiceComponentRequirement(_message.Message):
    __slots__ = ["infrastructure_element_candidates", "service_component_definition"]
    INFRASTRUCTURE_ELEMENT_CANDIDATES_FIELD_NUMBER: _ClassVar[int]
    SERVICE_COMPONENT_DEFINITION_FIELD_NUMBER: _ClassVar[int]
    infrastructure_element_candidates: _containers.RepeatedCompositeFieldContainer[_hlo_pb2.InfrastructureElement]
    service_component_definition: _hlo_pb2.ServiceComponent
    def __init__(self, service_component_definition: _Optional[_Union[_hlo_pb2.ServiceComponent, _Mapping]] = ..., infrastructure_element_candidates: _Optional[_Iterable[_Union[_hlo_pb2.InfrastructureElement, _Mapping]]] = ...) -> None: ...

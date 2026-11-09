from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor
PORT_PROTOCOL_UNSPECIFIED: PortProtocol
SCTP: PortProtocol
TCP: PortProtocol
UDP: PortProtocol

class Domain(_message.Message):
    __slots__ = ["id"]
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class InfrastructureElement(_message.Message):
    __slots__ = ["avg_power_consumption", "container_technology", "cpu_cores", "current_cpu_usage", "current_power_consumption", "current_ram", "domain", "hostname", "id", "low_level_orchestrator", "real_time_capable", "total_ram"]
    AVG_POWER_CONSUMPTION_FIELD_NUMBER: _ClassVar[int]
    CONTAINER_TECHNOLOGY_FIELD_NUMBER: _ClassVar[int]
    CPU_CORES_FIELD_NUMBER: _ClassVar[int]
    CURRENT_CPU_USAGE_FIELD_NUMBER: _ClassVar[int]
    CURRENT_POWER_CONSUMPTION_FIELD_NUMBER: _ClassVar[int]
    CURRENT_RAM_FIELD_NUMBER: _ClassVar[int]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    HOSTNAME_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    LOW_LEVEL_ORCHESTRATOR_FIELD_NUMBER: _ClassVar[int]
    REAL_TIME_CAPABLE_FIELD_NUMBER: _ClassVar[int]
    TOTAL_RAM_FIELD_NUMBER: _ClassVar[int]
    avg_power_consumption: float
    container_technology: str
    cpu_cores: float
    current_cpu_usage: float
    current_power_consumption: float
    current_ram: float
    domain: Domain
    hostname: str
    id: str
    low_level_orchestrator: LowLevelOrchestrator
    real_time_capable: bool
    total_ram: float
    def __init__(self, id: _Optional[str] = ..., total_ram: _Optional[float] = ..., cpu_cores: _Optional[float] = ..., avg_power_consumption: _Optional[float] = ..., real_time_capable: bool = ..., current_ram: _Optional[float] = ..., current_cpu_usage: _Optional[float] = ..., current_power_consumption: _Optional[float] = ..., domain: _Optional[_Union[Domain, _Mapping]] = ..., low_level_orchestrator: _Optional[_Union[LowLevelOrchestrator, _Mapping]] = ..., hostname: _Optional[str] = ..., container_technology: _Optional[str] = ...) -> None: ...

class LowLevelOrchestrator(_message.Message):
    __slots__ = ["domain", "id", "orchestration_type"]
    DOMAIN_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    ORCHESTRATION_TYPE_FIELD_NUMBER: _ClassVar[int]
    domain: Domain
    id: str
    orchestration_type: str
    def __init__(self, id: _Optional[str] = ..., orchestration_type: _Optional[str] = ..., domain: _Optional[_Union[Domain, _Mapping]] = ...) -> None: ...

class Port(_message.Message):
    __slots__ = ["number", "protocol"]
    NUMBER_FIELD_NUMBER: _ClassVar[int]
    PROTOCOL_FIELD_NUMBER: _ClassVar[int]
    number: int
    protocol: PortProtocol
    def __init__(self, number: _Optional[int] = ..., protocol: _Optional[_Union[PortProtocol, str]] = ...) -> None: ...

class RepoCredentials(_message.Message):
    __slots__ = ["password", "username"]
    PASSWORD_FIELD_NUMBER: _ClassVar[int]
    USERNAME_FIELD_NUMBER: _ClassVar[int]
    password: str
    username: str
    def __init__(self, username: _Optional[str] = ..., password: _Optional[str] = ...) -> None: ...

class Service(_message.Message):
    __slots__ = ["id"]
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class ServiceComponent(_message.Message):
    __slots__ = ["cliArgs", "containerType", "credentials", "envVars", "exposePorts", "id", "image", "infrastructure_element", "isJob", "is_private", "namespace", "ports", "service", "service_component_constraints", "timeout"]
    CLIARGS_FIELD_NUMBER: _ClassVar[int]
    CONTAINERTYPE_FIELD_NUMBER: _ClassVar[int]
    CREDENTIALS_FIELD_NUMBER: _ClassVar[int]
    ENVVARS_FIELD_NUMBER: _ClassVar[int]
    EXPOSEPORTS_FIELD_NUMBER: _ClassVar[int]
    ID_FIELD_NUMBER: _ClassVar[int]
    IMAGE_FIELD_NUMBER: _ClassVar[int]
    INFRASTRUCTURE_ELEMENT_FIELD_NUMBER: _ClassVar[int]
    ISJOB_FIELD_NUMBER: _ClassVar[int]
    IS_PRIVATE_FIELD_NUMBER: _ClassVar[int]
    NAMESPACE_FIELD_NUMBER: _ClassVar[int]
    PORTS_FIELD_NUMBER: _ClassVar[int]
    SERVICE_COMPONENT_CONSTRAINTS_FIELD_NUMBER: _ClassVar[int]
    SERVICE_FIELD_NUMBER: _ClassVar[int]
    TIMEOUT_FIELD_NUMBER: _ClassVar[int]
    cliArgs: _containers.RepeatedCompositeFieldContainer[ServiceComponentKeyValue]
    containerType: str
    credentials: RepoCredentials
    envVars: _containers.RepeatedCompositeFieldContainer[ServiceComponentKeyValue]
    exposePorts: bool
    id: str
    image: str
    infrastructure_element: InfrastructureElement
    isJob: bool
    is_private: bool
    namespace: str
    ports: _containers.RepeatedCompositeFieldContainer[Port]
    service: Service
    service_component_constraints: ServiceComponentConstraints
    timeout: str
    def __init__(self, id: _Optional[str] = ..., image: _Optional[str] = ..., ports: _Optional[_Iterable[_Union[Port, _Mapping]]] = ..., service: _Optional[_Union[Service, _Mapping]] = ..., service_component_constraints: _Optional[_Union[ServiceComponentConstraints, _Mapping]] = ..., infrastructure_element: _Optional[_Union[InfrastructureElement, _Mapping]] = ..., cliArgs: _Optional[_Iterable[_Union[ServiceComponentKeyValue, _Mapping]]] = ..., envVars: _Optional[_Iterable[_Union[ServiceComponentKeyValue, _Mapping]]] = ..., exposePorts: bool = ..., isJob: bool = ..., is_private: bool = ..., credentials: _Optional[_Union[RepoCredentials, _Mapping]] = ..., containerType: _Optional[str] = ..., namespace: _Optional[str] = ..., timeout: _Optional[str] = ...) -> None: ...

class ServiceComponentConstraints(_message.Message):
    __slots__ = ["constraints"]
    class ConstraintsEntry(_message.Message):
        __slots__ = ["key", "value"]
        KEY_FIELD_NUMBER: _ClassVar[int]
        VALUE_FIELD_NUMBER: _ClassVar[int]
        key: str
        value: float
        def __init__(self, key: _Optional[str] = ..., value: _Optional[float] = ...) -> None: ...
    CONSTRAINTS_FIELD_NUMBER: _ClassVar[int]
    constraints: _containers.ScalarMap[str, float]
    def __init__(self, constraints: _Optional[_Mapping[str, float]] = ...) -> None: ...

class ServiceComponentKeyValue(_message.Message):
    __slots__ = ["key", "value"]
    KEY_FIELD_NUMBER: _ClassVar[int]
    VALUE_FIELD_NUMBER: _ClassVar[int]
    key: str
    value: str
    def __init__(self, key: _Optional[str] = ..., value: _Optional[str] = ...) -> None: ...

class PortProtocol(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = []

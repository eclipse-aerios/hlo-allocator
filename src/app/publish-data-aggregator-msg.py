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
    For emulating HLO-FE-EP communication
    Send protobuf message with service id
    Use it as python module
    $ python3 -m  app.test_producer.fe_ep_fake
'''
from app.utils.nats_client import produce_message
from app.utils.log import get_app_logger


logger = get_app_logger()


binary_protobuf_msg =  b'\n\xee\x03\n\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w1\x15\x00 \xf8E\x1d\x00\x00\x00@%\x00\x00@@5\x00\x00\xd0A=\x00\x00\xd0AE\x00\x00@@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\x12\x9e\x02\n#urn:ngsi-ld:Service:05:Component:01\x12\x05nginx\x1a\x02\x08P\x1a\x03\x08\xbb\x03"\x18\n\x16urn:ngsi-ld:Service:05*\x002\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w1\x15\x00 \xf8E\x1d\x00\x00\x00@%\x00\x00@@5\x00\x00\xd0A=\x00\x00\xd0AE\x00\x00@@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\n\xe7\x05\n\xc9\x01\n)urn:ngsi-ld:InfrastructureElement:ncsrd-m\x15\x00\xe4:F\x1d\x00\x00\x00@%\x00\x00\x00@5\x00\x00`A=\x00\x00`AE\x00\x00\x00@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\n\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w1\x15\x00 \xf8E\x1d\x00\x00\x00@%\x00\x00@@5\x00\x00\xd8A=\x00\x00\xd8AE\x00\x00@@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\n\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w2\x15\x00(\xf8E\x1d\x00\x00\x00@%\x00\x00\x00@5\x00\x00\xa0@=\x00\x00\xa0@E\x00\x00\x00@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\x12\x7f\n#urn:ngsi-ld:Service:05:Component:02\x12\x06apache\x1a\x02\x08P\x1a\x03\x08\xbb\x03"\x18\n\x16urn:ngsi-ld:Service:05*-\n\x17\n\x10requiredCpuUsage\x15\x00\x00 A\n\x12\n\x0brequiredRam\x15\x00\x00\x80E'


pydantic_message = []


def send_message():
    '''
    Deliver message to NATS
    '''

    try:
        # Sending a message to the topic
        produce_binary_message(binary_protobuf_msg)
        # produce_message()
        # Wait for delivery confirmation

    except Exception as e:
        logger.error(e)

if __name__ == "__main__":
    send_message()

# Copyright (c) 2024 Contributors to the Eclipse Foundation
#
# See the NOTICE file(s) distributed with this work for additional
# information regarding copyright ownership.
#
# This program and the accompanying materials are made available under
# the terms of the Apache License, Version 2.0, which is available at
# https://www.apache.org/licenses/LICENSE-2.0
#
# SPDX-License-Identifier: Apache-2.0

"""Send a sample Data Aggregator input with python -m app.publish-data-aggregator-msg."""
import asyncio

from app.config import CONSUMER_TOPIC
from app.utils.nats_client import produce_binary_message


binary_protobuf_msg =  b'\n\xee\x03\n\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w1\x15\x00 \xf8E\x1d\x00\x00\x00@%\x00\x00@@5\x00\x00\xd0A=\x00\x00\xd0AE\x00\x00@@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\x12\x9e\x02\n#urn:ngsi-ld:Service:05:Component:01\x12\x05nginx\x1a\x02\x08P\x1a\x03\x08\xbb\x03"\x18\n\x16urn:ngsi-ld:Service:05*\x002\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w1\x15\x00 \xf8E\x1d\x00\x00\x00@%\x00\x00@@5\x00\x00\xd0A=\x00\x00\xd0AE\x00\x00@@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\n\xe7\x05\n\xc9\x01\n)urn:ngsi-ld:InfrastructureElement:ncsrd-m\x15\x00\xe4:F\x1d\x00\x00\x00@%\x00\x00\x00@5\x00\x00`A=\x00\x00`AE\x00\x00\x00@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\n\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w1\x15\x00 \xf8E\x1d\x00\x00\x00@%\x00\x00@@5\x00\x00\xd8A=\x00\x00\xd8AE\x00\x00@@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\n\xca\x01\n*urn:ngsi-ld:InfrastructureElement:ncsrd-w2\x15\x00(\xf8E\x1d\x00\x00\x00@%\x00\x00\x00@5\x00\x00\xa0@=\x00\x00\xa0@E\x00\x00\x00@J\x16\n\x14urn:ngsi-ld:Domain:1Rf\n"urn:ngsi-ld:LowLevelOrchestrator:1\x12\x16\n\x14urn:ngsi-ld:Domain:1\x1a(urn:ngsi-ld:OrchestrationType:Kubernetes\x12\x7f\n#urn:ngsi-ld:Service:05:Component:02\x12\x06apache\x1a\x02\x08P\x1a\x03\x08\xbb\x03"\x18\n\x16urn:ngsi-ld:Service:05*-\n\x17\n\x10requiredCpuUsage\x15\x00\x00 A\n\x12\n\x0brequiredRam\x15\x00\x00\x80E'


async def send_message():
    # The fixture contains allocation requirements, not a deployment plan.
    await produce_binary_message(binary_protobuf_msg, subject=CONSUMER_TOPIC)


if __name__ == "__main__":
    asyncio.run(send_message())

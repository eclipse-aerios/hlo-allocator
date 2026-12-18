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

'''
    HLO Allocator (fake / non-AI version)
    a) Receive NATS message ('data2allocator' subject) from HLO_DATA_AGGREGATOR, according to protobuf 'message HLOAllocatorInput'
    b) Query CB for Service Component status
    c) Pick first candidate IE (no AI selection in this fake implementation)
    d) Create message for HLO_Deployment_Engine, according to protobuf 'message HLODeploymentEngineOutput'
    e) Produce message to NATS ('allocator2deployment' subject) to HLO_Deployment_Engine

    For developing use the following to access the NATS server (VPN is required first)
    kubectl port-forward -n nats svc/nats 4222:4222

'''
import asyncio

from app import loop
from app import config
from app.utils.log import get_app_logger

logger = get_app_logger()
logger.info('**Allocator service started**')
logger.info("Development mode: %s", config.DEV)
logger.info("CB URL: %s", config.API_URL)
logger.info("CB PORT: %s", config.API_PORT)
logger.info("NATS BROKER: %s", config.consumer_config['bootstrap.servers'])
logger.info("CONSUMER_TOPIC: %s", config.CONSUMER_TOPIC)
logger.info("PRODUCER_TOPIC: %s", config.PRODUCER_TOPIC)
logger.info("TOKEN_URL: %s", config.TOKEN_URL)


def main():
    '''
        Entrypoint
        Get in the loop waiting for NATS events
    '''
    asyncio.run(loop.run())

if __name__ == "__main__":
    main()

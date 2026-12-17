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

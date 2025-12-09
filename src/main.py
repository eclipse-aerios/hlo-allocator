'''
    HLO Data Aggregator
    a) Receive Redapanda message ('fe2data' topic) from HLO_FE_EP, according to protobuf 'message HLOFEInput' 
    b) Query CB for Service data
    c) Format query with minimum IE requirements for CB
    d) Query CB for candidate IEs
    e) Create message for HLO_Allocator, according to protobuf 'message HLOAllocatorOutput'
    f) Produce message to redpanda ('data2allocator' topic) to HLO_Allocator

    For developing use the following to access redpanDa (VPN is required first)
    kubectl port-forward -n redpanda svc/redpanda 9093:9093
    And add a record in /etc/hosts:
        127.0.0.1  redpanda-0.redpanda.redpanda.svc.cluster.local

'''
from app import loop
from app import config
from app.utils.log import get_app_logger

logger = get_app_logger()
logger.info('**Data aggregator service started**')
logger.info("Development mode: %s", config.DEV)
logger.info("CB URL: %s", config.API_URL)
logger.info("CB PORT: %s", config.API_PORT)
# logger.info("REDPANDA BROKER: %s", config.consumer_config['bootstrap.servers'])
# logger.info("GROUP_ID: %s", config.consumer_config['group.id'])
# logger.info("OFFSET_RESET: %s", config.consumer_config['auto.offset.reset'])
logger.info("CONSUMER_TOPIC: %s", config.CONSUMER_TOPIC)
logger.info("PRODUCER_TOPIC: %s", config.PRODUCER_TOPIC)
logger.info("TOKEN_URL: %s", config.TOKEN_URL)


def main():
    '''
        Entrypoint
        Get in the loop waiting for kafka events
    '''
    loop.run()

if __name__ == "__main__":
    main()

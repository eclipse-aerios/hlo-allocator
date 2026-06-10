'''
    Component runtime Control
    Subscribe to kafka and wait for events from HLO_DATA_AGGREGATOR....
'''
from confluent_kafka import Consumer, KafkaException
from app.config import consumer_config, CONSUMER_TOPIC
from app.utils.log import get_app_logger
from app.utils.kafka_client import parse_from_bytes, produce_message

logger = get_app_logger()


def run():
    '''
        Staying on a loop and awaiting redpanda messages
        Messages should be binary formated and modeled according to protobuf models in gitlab:
          https://gitlab.aeros-project.eu/wp3/t3.3/specs
    '''
    consumer = Consumer(consumer_config)
    # Subscribe to the topic
    consumer.subscribe([CONSUMER_TOPIC])

    try:
        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                # No message was received before the timeout expired.
                continue
            if msg.error():
                if msg.error().code() == KafkaException:
                    # End of partition event
                    logger.error('%s %s reached end at offset %s\n',
                                 msg.topic(), msg.partition(), {msg.offset()})
                else:
                    logger.error('Error recceiving message: %s', msg.error())
                    raise KafkaException(msg.error())
            else:
                # Process the message
                event_data = msg.value()  #.decode('utf-8')
                logger.info('Message received: %s', event_data)

                #  Parse protobuf msg and get Service Id
                input_protbuf_msg = parse_from_bytes(event_data)
                # logger.info("Deserialize input from RedPanda: %s", input_protbuf_msg)

                logger.info("INPUT RECEIVED FROM DATA-AGGREGATOR - CREATING NON AI SUPPORTED OUTPUT ")
                logger.info("PLEASE MAKE AN AI SELECTION AMONG SERVICE COMPONENTS CANDIDATE IEs")

                # msg_2_deployment = create_service_component_allocation(input_protbuf_msg.service_component_requirements)
                produce_message(input_protbuf_msg.service_component_requirements)
                
                # count = 0
                # for scomp_req in protbuf_msg.service_component_requirements:
                #     count+=1
                #     logger.info("Service component%s: %s",count, scomp_req)
                
  
                consumer.commit(asynchronous=True)
    except KeyboardInterrupt:
        pass
    except Exception as ex:
        logger.error(ex.with_traceback())
    finally:
        # Close the consumer
        consumer.close()

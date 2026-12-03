import json
from confluent_kafka import Producer, Consumer
from backend.config import kafka_client_config


def make_producer():
    return Producer(kafka_client_config())


def publish(producer, topic, payload, key=None):
    producer.produce(topic, key=key, value=json.dumps(payload).encode("utf-8"))
    producer.poll(0)


def make_consumer(group_id, topics):
    config = kafka_client_config()
    config.update({
        "group.id": group_id,
        "auto.offset.reset": "latest",
        "enable.auto.commit": True,
    })
    consumer = Consumer(config)
    consumer.subscribe(topics)
    return consumer

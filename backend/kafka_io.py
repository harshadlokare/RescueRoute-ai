import json
from confluent_kafka import Producer, Consumer
from backend.config import KAFKA_BOOTSTRAP_SERVERS

def make_producer():
    return Producer({"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS})

def publish(producer, topic, payload, key=None):
    producer.produce(topic, key=key, value=json.dumps(payload).encode("utf-8"))
    producer.poll(0)

def make_consumer(group_id, topics):
    consumer = Consumer({
        "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
        "group.id": group_id,
        "auto.offset.reset": "latest",
        "enable.auto.commit": True,
    })
    consumer.subscribe(topics)
    return consumer

import json
import os
import random
import time
from datetime import datetime, timezone
from confluent_kafka import Producer, Consumer
from backend.config import KAFKA_BOOTSTRAP_SERVERS, ROAD_TELEMETRY_TOPIC, TRAFFIC_ACTIONS_TOPIC
from backend.city import ROADS

def now():
    return datetime.now(timezone.utc).isoformat()

def main():
    producer = Producer({"bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS})
    consumer = Consumer({
        "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
        "group.id": "rescueroute-simulator",
        "auto.offset.reset": "latest",
        "enable.auto.commit": True,
    })
    consumer.subscribe([TRAFFIC_ACTIONS_TOPIC])
    print("RescueRoute city simulator running. Press Ctrl+C to stop.")
    try:
        while True:
            for road_id, road in ROADS.items():
                vehicles = random.randint(4, road.capacity)
                speed = round(random.uniform(8, road.speed_limit_kmh), 1)
                congestion = min(100, round((vehicles / road.capacity) * 100))
                event = {
                    "road_id": road_id,
                    "vehicle_count": vehicles,
                    "average_speed_kmh": speed,
                    "congestion_pct": congestion,
                    "blocked": False,
                    "timestamp": now(),
                }
                producer.produce(ROAD_TELEMETRY_TOPIC, key=road_id, value=json.dumps(event).encode())
            producer.flush(2)

            msg = consumer.poll(0.1)
            if msg and not msg.error():
                action = json.loads(msg.value().decode())
                print(f"\n[ACTION RECEIVED] {action}\n")
            time.sleep(float(os.getenv("SIMULATOR_INTERVAL_SECONDS", "1")))
    except KeyboardInterrupt:
        print("\nSimulator stopped.")
    finally:
        consumer.close()
        producer.flush(2)

if __name__ == "__main__":
    main()

"""Verify Kafka connectivity and list RescueRoute topics (local or Confluent Cloud)."""
from confluent_kafka.admin import AdminClient
from backend.config import kafka_client_config

EXPECTED_TOPICS = [
    "road-telemetry",
    "road-incidents",
    "ambulance-events",
    "route-decisions",
    "traffic-actions",
]


def main():
    admin = AdminClient(kafka_client_config())
    metadata = admin.list_topics(timeout=15)
    print(f"Connected to Kafka cluster: {metadata.cluster_id}")
    existing = set(metadata.topics)
    missing = [topic for topic in EXPECTED_TOPICS if topic not in existing]
    for topic in EXPECTED_TOPICS:
        status = "FOUND" if topic in existing else "MISSING"
        print(f"{status:7} {topic}")
    if missing:
        print("\nCreate the missing topics in Kafka/Confluent Cloud, then rerun this check.")
        raise SystemExit(2)
    print("\nKafka connectivity and required topic checks passed.")


if __name__ == "__main__":
    main()

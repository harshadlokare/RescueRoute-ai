"""Environment-backed configuration for local Kafka or Confluent Cloud."""
import os
from dotenv import load_dotenv

load_dotenv()

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_API_KEY = os.getenv("KAFKA_API_KEY", "")
KAFKA_API_SECRET = os.getenv("KAFKA_API_SECRET", "")
KAFKA_SECURITY_PROTOCOL = os.getenv("KAFKA_SECURITY_PROTOCOL", "SASL_SSL" if KAFKA_API_KEY else "PLAINTEXT")
KAFKA_SASL_MECHANISM = os.getenv("KAFKA_SASL_MECHANISM", "PLAIN")

ROAD_TELEMETRY_TOPIC = os.getenv("ROAD_TELEMETRY_TOPIC", "road-telemetry")
ROAD_INCIDENTS_TOPIC = os.getenv("ROAD_INCIDENTS_TOPIC", "road-incidents")
AMBULANCE_EVENTS_TOPIC = os.getenv("AMBULANCE_EVENTS_TOPIC", "ambulance-events")
ROUTE_DECISIONS_TOPIC = os.getenv("ROUTE_DECISIONS_TOPIC", "route-decisions")
TRAFFIC_ACTIONS_TOPIC = os.getenv("TRAFFIC_ACTIONS_TOPIC", "traffic-actions")


def kafka_client_config():
    """Return common confluent-kafka settings for local Kafka or Confluent Cloud."""
    config = {
        "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
        "client.id": "rescueroute-ai",
    }
    if KAFKA_API_KEY or KAFKA_API_SECRET:
        if not (KAFKA_API_KEY and KAFKA_API_SECRET):
            raise RuntimeError("Set both KAFKA_API_KEY and KAFKA_API_SECRET for Confluent Cloud.")
        config.update({
            "security.protocol": KAFKA_SECURITY_PROTOCOL,
            "sasl.mechanism": KAFKA_SASL_MECHANISM,
            "sasl.username": KAFKA_API_KEY,
            "sasl.password": KAFKA_API_SECRET,
        })
    return config

import os

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
ROAD_TELEMETRY_TOPIC = "road-telemetry"
ROAD_INCIDENTS_TOPIC = "road-incidents"
AMBULANCE_EVENTS_TOPIC = "ambulance-events"
ROUTE_DECISIONS_TOPIC = "route-decisions"
TRAFFIC_ACTIONS_TOPIC = "traffic-actions"

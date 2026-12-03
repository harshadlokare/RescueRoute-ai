# Architecture

## Local proof of concept

The simulator publishes raw road telemetry and incident/ambulance events to Kafka. The FastAPI backend consumes those events and maintains an in-memory current-state projection. When an ambulance dispatch event arrives, the local decision engine evaluates the road graph using the latest known road conditions and publishes a route decision plus a traffic action.

This local implementation is intentionally transparent and deterministic. It is the executable baseline used to validate the event flow and user experience.

## Confluent-native target

For the hackathon deployment, the local projection/decision components are to be mapped to:
1. Confluent Kafka topics for source and action events.
2. Confluent Flink SQL for event-time processing, enrichment, congestion aggregation and current-state tables.
3. Lightning Tables for serving current city/road state.
4. RTCE/MCP for agent access to live state.
5. Confluent Streaming Agents and `AI_RUN_AGENT` for event-driven reasoning.
6. Decision/action topics consumed by the simulator or downstream action service.

Do not claim the local FastAPI projection is a Lightning Table or that the local deterministic planner is a Confluent Streaming Agent.

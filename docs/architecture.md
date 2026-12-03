# Architecture

## Executable application path

The simulator publishes synthetic road telemetry to Kafka. The backend consumes road telemetry, incident and ambulance events into an in-memory state projection. On ambulance dispatch or an explicit replan request, a deterministic route engine evaluates the road graph, emits an explainable route decision and publishes a simulated traffic action. The simulator consumes that action.

The Kafka connection is configurable: local Docker Kafka for an offline demo, or Confluent Cloud Kafka using SASL_SSL/PLAIN credentials from `.env`.

## Confluent Cloud integration boundary

| Confluent capability | Status in this repository |
|---|---|
| Confluent Cloud Kafka | Supported by the Python client configuration; judge supplies cluster, topics and credentials |
| Flink SQL | Documented evaluation path; SQL workspace/jobs are not provisioned by this code |
| Schema Registry | Typed-schema migration is documented; current application publishes plain JSON bytes |
| Lightning Tables | Optional cloud extension; not provisioned by this code |
| RTCE/MCP | Proposed agent-context integration; not provisioned by this code |
| Streaming Agents / `AI_RUN_AGENT` | Not implemented in this starter; see current Confluent Intelligence docs and the extension plan |

Do not describe the local Python state projection as a Lightning Table or the deterministic route engine as a Confluent Streaming Agent. The Confluent Cloud Kafka integration is real; the other items are explicitly future/optional extensions.

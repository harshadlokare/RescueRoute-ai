# Confluent Cloud judge guide

This guide explains which Confluent components are executable in this repository today and how a judge can inspect the streaming data in a Confluent Cloud environment.

## 1. Working integration included in this repository

- `confluent-kafka` Python producer and consumer.
- Configurable bootstrap endpoint and cluster API key/secret.
- SASL_SSL + SASL/PLAIN authentication when credentials are set.
- Five application topics listed in the root README.
- A smoke test: `python -m scripts.check_kafka`.

The application currently serializes event values as plain JSON bytes (not Confluent Schema Registry wire format). Kafka topic visibility and message inspection work with this format. For strongly typed Flink tables and Lightning Tables, follow the schema steps below.

## 2. Provision Confluent Cloud Kafka

1. Create/select an environment and Kafka cluster.
2. Open the cluster's **Clients** page and create a Python client API key/secret.
3. Copy the bootstrap server endpoint.
4. Create the five topics from the root README.
5. Put endpoint and credentials in the local `.env` file. Never commit the secret.
6. From the project root, activate the virtual environment and run:

```powershell
python -m scripts.check_kafka
```

Expected output includes `Connected to Kafka cluster` and `FOUND` for all five topics. Start the backend and simulator, trigger a dispatch and accident, and inspect topic messages in the Confluent Cloud UI.

## 3. Flink SQL: inspect the live stream

In Confluent Cloud, open the Flink workspace for the same environment/region and select the Kafka cluster as the database. Existing Kafka topics are surfaced as Flink tables when their metadata/schema is available. Since this starter currently publishes plain JSON bytes without Schema Registry schemas, an inferred table may expose the payload as raw bytes (`val`) rather than typed JSON columns.

A portable first check is to open the Flink catalog/table browser, locate `road-telemetry`, inspect its inferred `SHOW CREATE TABLE` definition, and run a bounded preview/query supported by the workspace. If the inferred table exposes raw bytes, use the topic browser for decoded JSON inspection or implement the Schema Registry enhancement before expecting typed SQL columns.

### Typed schema path (recommended extension)

To get typed Flink SQL columns, evolve the Python producers to use Confluent Schema Registry serializers and register JSON Schema, Avro or Protobuf schemas for each event type. Then Flink can infer the topic schema and expose fields as table columns. Do not simply mark the existing raw-JSON payload as `json-registry`: the bytes must use Confluent's Schema Registry wire format and a registered schema.

Example of the kind of query a judge can run **after** a typed `road_telemetry` table is visible in the Flink catalog:

```sql
SELECT
  road_id,
  AVG(average_speed_kmh) AS avg_speed_kmh,
  MAX(congestion_pct) AS peak_congestion_pct,
  COUNT(*) AS telemetry_events
FROM road_telemetry
GROUP BY road_id;
```

Use the exact table and column names shown by `SHOW CREATE TABLE` in your environment. This query is a Flink SQL extension example; the current repository does not provision that table or submit a Flink job automatically.

Official references:
- [Flink SQL CREATE TABLE and inferred tables](https://docs.confluent.io/cloud/current/flink/reference/statements/create-table.html)
- [Flink SQL examples](https://docs.confluent.io/cloud/current/flink/reference/sql-examples.html)

## 4. Lightning Tables

Lightning Tables make topic data available for low-latency SQL queries and MCP/API access. To evaluate this extension:

1. Use a supported Confluent Cloud cluster type and AWS region (check the current prerequisites in the official docs).
2. Register a supported Schema Registry schema (Avro, Protobuf or JSON Schema) for the topic. The current plain-JSON publisher does not register one.
3. Ensure the operator has the required `CloudClusterAdmin` role.
4. In the Confluent Cloud topic details, enable a Lightning Table for a schema-backed topic and wait for ingestion.
5. Query the Lightning Table in the supported console/API/MCP interface.

This repository does not automatically enable Lightning Tables or claim that its in-memory Python dictionary is one. Official guide: [Lightning Tables for Topics](https://docs.confluent.io/cloud/current/topics/lightning-tables.html).

## 5. Real-Time Context Engine (RTCE), MCP and Streaming Agents

The natural next step is to expose the latest road/incident/ambulance state as agent context and allow an agent to propose a route action. Confluent's Real-Time Context Engine exposes real-time Kafka context to external agents through MCP; Confluent Streaming Agents are declarative agents defined through Flink SQL and can invoke configured tools.

For a hackathon implementation, keep a human/simulation approval boundary before any traffic action. A safe extension sequence is:

1. Register typed event schemas and build a Flink-maintained current-state view.
2. Enable Lightning Tables on the relevant schema-backed topic(s), if supported by the cluster/region.
3. Expose only the required read tools/context through RTCE/MCP.
4. Define a Streaming Agent with a narrow prompt and constrained tools that returns a structured route recommendation.
5. Validate the recommendation against the road graph and blocked-road rules in a deterministic guardrail before publishing `traffic-actions`.
6. Log the agent input references, structured output, guardrail result and final action for judge review.

The exact availability, SQL syntax, model configuration and permissions for these Confluent Intelligence features can change and may depend on account/region access. Follow the current product docs and the Flink workspace's own statement templates; do not paste speculative `CREATE AGENT` statements into an environment where the feature is not enabled.

Official references:
- [Confluent AI and ML overview](https://docs.confluent.io/cloud/current/ai/overview.html)
- [Create and run Streaming Agents](https://docs.confluent.io/cloud/current/ai/streaming-agents/create-and-run-streaming-agents.html)
- [CREATE AGENT statement](https://docs.confluent.io/cloud/current/flink/reference/statements/create-agent.html)

## 6. Judge checklist

- [ ] `python -m scripts.check_kafka` connects to the intended cluster.
- [ ] Five topics exist in the cluster.
- [ ] Simulator publishes `road-telemetry` continuously.
- [ ] Dispatch and accident API calls produce events.
- [ ] Backend publishes `route-decisions` and `traffic-actions`.
- [ ] Simulator terminal prints received traffic actions.
- [ ] Flink catalog can discover the topics; schema-backed typed tables are an optional extension.
- [ ] Lightning Tables / RTCE / Streaming Agents are demonstrated only if enabled and actually provisioned in the judge's Confluent environment.

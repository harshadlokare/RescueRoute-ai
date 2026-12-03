# RescueRoute AI 🚑

**An event-driven emergency-response simulation: streaming city telemetry → live risk detection → explainable route decisions → simulated traffic actions.**

RescueRoute demonstrates how a city-response workflow can react to changing road conditions instead of relying on a one-time route calculation. A deterministic local agent makes the demo repeatable; Confluent Cloud can be used as the managed Kafka backbone, with Flink SQL exploration and an explicitly documented path to Confluent Intelligence capabilities.

> **Simulation only.** This is a hackathon prototype, not a real emergency-dispatch, navigation, or traffic-signal-control system. All roads, ETAs, congestion, incidents, and outcomes are synthetic.

## What judges can run

| Mode | What it proves | Requirements |
|---|---|---|
| **A. Local quickstart** | Full end-to-end demo with local Kafka, simulator, API, dashboard and deterministic route agent | Docker + Python |
| **B. Confluent Cloud** | Same Python producer/consumer application connected to a real Confluent Kafka cluster; topics and events visible in Confluent Cloud | Confluent Cloud Kafka cluster + API key |
| **C. Confluent stream-processing exploration** | Inspect the live event topics in Flink SQL; extend with typed Schema Registry schemas, Lightning Tables and Streaming Agents where enabled | Confluent Cloud features/permissions/region eligibility |

**Important implementation boundary:** this repository includes a working Confluent Cloud Kafka client configuration. It does **not** pretend the local Python state store is a Lightning Table or the deterministic route planner is a Confluent Streaming Agent. Those are separate Confluent-native extensions described in [`docs/confluent-cloud.md`](docs/confluent-cloud.md). The repository does not claim those cloud resources have been provisioned by the project authors.

## Architecture

```text
                  ┌─────────────────────────────┐
                  │   Synthetic city simulator  │
                  └──────────────┬──────────────┘
                                 │
                    road telemetry / incidents
                                 ▼
                 ┌───────────────────────────────┐
                 │ Kafka topics                  │
                 │ road-telemetry                │
                 │ road-incidents                │
                 │ ambulance-events              │
                 └──────────────┬────────────────┘
                                │
                    ┌───────────▼───────────┐
                    │ FastAPI event service │
                    │ live state projection │
                    │ route decision engine │
                    └───────────┬───────────┘
                                │
                    route-decisions / traffic-actions
                                ▼
                    ┌───────────────────────┐
                    │ Simulator + dashboard│
                    └───────────────────────┘

       Kafka can be local Docker Kafka OR Confluent Cloud.
       Confluent Cloud Flink SQL can independently inspect/process the topics.
```

## Quickstart A — run locally (Windows)

### Prerequisites

- Windows 10/11
- Docker Desktop running
- Python 3.11 or newer
- Git

### 1. Start local Kafka

From the repository root:

```powershell
docker compose up -d
docker compose ps
```

Kafka UI: <http://localhost:8080>

### 2. Create the Python environment

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks environment activation, run this once in PowerShell:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

For local mode, keep `KAFKA_BOOTSTRAP_SERVERS=localhost:9092` and leave `KAFKA_API_KEY` and `KAFKA_API_SECRET` blank in `.env`.

### 3. Start the backend

Terminal 1 (repository root, virtual environment active):

```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Dashboard: <http://localhost:8000>  
API docs: <http://localhost:8000/docs>

### 4. Start the city simulator

Terminal 2:

```powershell
.\.venv\Scripts\Activate.ps1
python -m simulator.main
```

You should see the simulator running and road telemetry arriving. The dashboard should start showing road state.

### 5. Run the scenario

Use the dashboard buttons, or run these in another PowerShell window:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/api/ambulance/dispatch
Invoke-RestMethod -Method Post http://localhost:8000/api/incidents/accident
Invoke-RestMethod -Method Post http://localhost:8000/api/decisions/replan
```

Expected behavior: dispatch produces a route decision; injecting an accident blocks the affected road in the simulation; replanning chooses an available alternative and emits a traffic action. Watch the simulator terminal and Kafka UI topics.

Clear incidents:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/api/incidents/clear
```

### 6. Run automated tests

```powershell
python -m pytest -q
```

Unit tests do not require Kafka or Confluent Cloud.

## Quickstart B — use Confluent Cloud instead of local Kafka

This mode connects the **same Python application** to a Confluent Cloud Kafka cluster. Do not start the local Kafka Docker service for this mode.

1. Create or select a Confluent Cloud environment and Kafka cluster.
2. In the cluster's **Clients** page, choose Python and create a cluster API key/secret. Copy the **Bootstrap server** endpoint and credentials. Use a key scoped to this cluster and grant the application the required topic read/write permissions.
3. In Confluent Cloud **Topics**, create these five topics with the exact names:
   - `road-telemetry`
   - `road-incidents`
   - `ambulance-events`
   - `route-decisions`
   - `traffic-actions`
4. Copy `.env.example` to `.env` if you have not already. Edit `.env`:

```dotenv
KAFKA_BOOTSTRAP_SERVERS=pkc-xxxxx.region.provider.confluent.cloud:9092
KAFKA_API_KEY=YOUR_CLUSTER_API_KEY
KAFKA_API_SECRET=YOUR_CLUSTER_API_SECRET
KAFKA_SECURITY_PROTOCOL=SASL_SSL
KAFKA_SASL_MECHANISM=PLAIN
```

Replace the bootstrap value with the exact endpoint from your cluster. Do not commit `.env`; it is ignored by Git. Never paste API secrets into an issue, screenshot, or public repository.

5. Start the backend and simulator exactly as in local Quickstart steps 3–4. Both processes read `.env` and use TLS + SASL/PLAIN when credentials are present.
6. Trigger dispatch/accident/replan. In Confluent Cloud, open **Topics** and inspect the five topics. You should see telemetry and event records in the input topics, plus route decisions/actions in the output topics.

The Python client uses Confluent's supported `confluent-kafka` client and the standard Confluent Cloud SASL_SSL/PLAIN configuration. See [Confluent Python client docs](https://docs.confluent.io/kafka-clients/python/current/overview.html) and [Confluent Cloud client quickstart](https://docs.confluent.io/cloud/current/client-apps/config-client.html).

## Confluent-native evaluation guide

After the Cloud Kafka mode is working, follow [`docs/confluent-cloud.md`](docs/confluent-cloud.md). It covers:

- Flink SQL: discovering the topics and querying the event stream
- Schema Registry: why typed schemas are needed for strongly typed Flink tables and Lightning Tables
- Lightning Tables: enabling a low-latency query surface when the cluster, region, schema and permissions meet the product prerequisites
- Real-Time Context Engine (RTCE)/MCP and Streaming Agents: a proposed next-stage agent integration, with clear prerequisites and no false claim that it is already deployed

Some Confluent Intelligence capabilities are region-, cluster-, account-, and permission-dependent. Judges can still evaluate the working Confluent Kafka integration if a particular preview/feature is not enabled in their environment.

## Kafka topic contract

All current application messages are JSON objects encoded as UTF-8 bytes. Keys are strings.

| Topic | Producer | Consumer | Purpose |
|---|---|---|---|
| `road-telemetry` | Simulator | Backend | Synthetic vehicle count, speed, congestion and road ID |
| `road-incidents` | Backend/API | Backend | Accident/road closure events |
| `ambulance-events` | Backend/API | Backend | Ambulance dispatch state |
| `route-decisions` | Backend | Judge / dashboard tooling | Selected route, status and explanation |
| `traffic-actions` | Backend | Simulator | Simulated emergency-route action |

The topic names can be overridden using the corresponding environment variables in `backend/config.py`.

## Repository layout

```text
backend/       FastAPI service, Kafka integration, state and route decision engine
simulator/     Synthetic city event producer and action consumer
frontend/      Live dashboard
scripts/       Cloud connectivity/topic smoke checks
tests/         Unit tests
 docs/         Architecture, demo script and Confluent Cloud guide
```

## Troubleshooting

- **Connection refused on localhost:9092:** make sure Docker Desktop is running and run `docker compose ps`.
- **Confluent authentication failure:** verify the bootstrap endpoint, API key/secret pair, and cluster-level ACL/RBAC permissions. Use an API key created for the Kafka cluster, not an unrelated Schema Registry key.
- **Unknown topic:** create all five topics in the Confluent Cloud UI or check the topic spelling.
- **No dashboard events:** ensure both backend and simulator are running from the repository root and both use the same `.env` Kafka target.
- **PowerShell venv activation blocked:** use the `Set-ExecutionPolicy` command above, or run `.venv\Scripts\python.exe -m ...` directly.

## Safety and limitations

This is a synthetic, single-ambulance city graph. The route planner is deterministic and explainable, not a trained model or a production emergency routing system. The dashboard's ETA and traffic data are simulated. The prototype does not connect to emergency services, GPS, real traffic lights, hospitals, or public infrastructure.

## License

MIT — see [`LICENSE`](LICENSE).

<<<<<<< HEAD
# RescueRoute AI

**A real-time emergency corridor simulator powered by Kafka and an event-driven AI decision loop.**

RescueRoute simulates a small city, live traffic, an ambulance, road incidents, and adaptive route decisions. The local version runs with Docker Kafka and Python. It is deliberately deterministic enough for repeatable demos.

> Safety note: this is an educational simulation, not a real emergency dispatch or traffic-control system. All impact and ETA figures are simulated.

## Local architecture

```text
Python city simulator
  ├─ publishes road telemetry ──> Kafka: road-telemetry
  ├─ publishes incidents ───────> Kafka: road-incidents
  └─ consumes traffic actions <── Kafka: traffic-actions
                                      ▲
                                      │
FastAPI backend                      │
  ├─ consumes telemetry/incidents ───┘
  ├─ maintains current city state
  ├─ detects ambulance route risk
  ├─ runs the local route-response agent
  ├─ publishes decisions/actions
  └─ serves the live dashboard
```

The local agent is a deterministic, explainable baseline. This keeps the complete loop testable without an LLM or cloud account. The Confluent Cloud implementation (Flink SQL, Streaming Agents, Lightning Tables and RTCE/MCP) is a later deployment target; it is not falsely represented as running in this local starter.

## Requirements

- Windows 10/11
- Docker Desktop with Docker Compose
- Python 3.11+
- Git

## 1. Start Kafka

```powershell
docker compose up -d
docker compose ps
```

Kafka UI: http://localhost:8080

## 2. Create the Python environment

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 3. Start the backend/dashboard

In terminal 1:

```powershell
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

Dashboard: http://localhost:8000

## 4. Start the city simulator

In terminal 2:

```powershell
python -m simulator.main
```

The simulator publishes telemetry every second and listens for actions from the backend.

## 5. Trigger the demo

Use the dashboard buttons:
- **Dispatch ambulance**
- **Inject accident**
- **Block current route** (forces replanning)

Or use PowerShell:

```powershell
Invoke-RestMethod -Method Post http://localhost:8000/api/incidents/accident
Invoke-RestMethod -Method Post http://localhost:8000/api/ambulance/dispatch
```

## 6. Run tests

The unit tests do not require Kafka:

```powershell
python -m pytest
```

## Kafka topics

| Topic | Key | Purpose |
|---|---|---|
| `road-telemetry` | road_id | Current road conditions |
| `road-incidents` | incident_id | Accidents and closures |
| `ambulance-events` | ambulance_id | Dispatch and location |
| `route-decisions` | ambulance_id | Explainable agent decisions |
| `traffic-actions` | action_id | Actions consumed by simulator |

## Project status

- [x] Local Kafka infrastructure
- [x] Deterministic city graph and route planner
- [x] Event simulator and fault injection
- [x] Local event-driven decision loop
- [x] Dashboard and API
- [x] Unit tests for routing and decision logic
- [ ] Confluent Cloud deployment
- [ ] Flink SQL current-state pipeline
- [ ] Lightning Tables + RTCE/MCP integration
- [ ] Confluent Streaming Agent / `AI_RUN_AGENT`

## Repository structure

```text
backend/       FastAPI API, Kafka consumer, state, decision engine
simulator/     City telemetry and action consumer
frontend/      Dashboard static assets
tests/         Unit tests
docs/          Architecture and demo notes
```

## License

MIT. See `LICENSE`.
=======
# RescueRoute-ai
>>>>>>> 90bfb1f9f04642233d4047cbce29be7d0e56fc6c

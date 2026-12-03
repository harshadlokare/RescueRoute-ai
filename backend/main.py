import json
import threading
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.config import *
from backend.city import ROADS
from backend.state import CityState
from backend.kafka_io import make_consumer, make_producer, publish
from backend.decision_engine import build_decision

state = CityState()
producer = None
consumer_thread = None
stop_event = threading.Event()

def now():
    return datetime.now(timezone.utc).isoformat()

def consume_events():
    consumer = make_consumer("rescueroute-backend", [ROAD_TELEMETRY_TOPIC, ROAD_INCIDENTS_TOPIC, AMBULANCE_EVENTS_TOPIC])
    try:
        while not stop_event.is_set():
            msg = consumer.poll(0.5)
            if msg is None:
                continue
            if msg.error():
                continue
            event = json.loads(msg.value().decode("utf-8"))
            if msg.topic() == ROAD_TELEMETRY_TOPIC:
                state.update_road(event)
            elif msg.topic() == ROAD_INCIDENTS_TOPIC:
                state.update_incident(event)
            elif msg.topic() == AMBULANCE_EVENTS_TOPIC:
                state.update_ambulance(event)
                if event.get("dispatched"):
                    snapshot = state.snapshot()
                    decision = build_decision(snapshot["ambulance"], snapshot["roads"], snapshot["incidents"])
                    decision["created_at"] = now()
                    state.set_decision(decision)
                    publish(producer, ROUTE_DECISIONS_TOPIC, decision, decision["ambulance_id"])
                    if decision["status"] == "PENDING_APPROVAL":
                        publish(producer, TRAFFIC_ACTIONS_TOPIC, {
                            "action_id": f"ACTION-{int(time.time())}",
                            "type": "SET_EMERGENCY_ROUTE",
                            "ambulance_id": decision["ambulance_id"],
                            "route": decision["route"],
                            "created_at": now(),
                        }, decision["ambulance_id"])
    finally:
        consumer.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    global producer, consumer_thread
    producer = make_producer()
    stop_event.clear()
    consumer_thread = threading.Thread(target=consume_events, daemon=True)
    consumer_thread.start()
    yield
    stop_event.set()
    if consumer_thread:
        consumer_thread.join(timeout=2)
    if producer:
        producer.flush(2)

app = FastAPI(title="RescueRoute AI", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def dashboard():
    return FileResponse("frontend/index.html")

@app.get("/api/state")
def get_state():
    return state.snapshot()

@app.post("/api/ambulance/dispatch")
def dispatch_ambulance():
    event = {
        "ambulance_id": "AMB-01",
        "current_node": "A",
        "destination_node": "H1",
        "dispatched": True,
        "status": "EN_ROUTE",
        "timestamp": now(),
    }
    publish(producer, AMBULANCE_EVENTS_TOPIC, event, "AMB-01")
    return {"message": "Ambulance dispatch event published", "event": event}

@app.post("/api/incidents/accident")
def inject_accident():
    # R2 is the direct northern route toward the hospital.
    event = {
        "incident_id": f"INC-{int(time.time())}",
        "type": "ACCIDENT",
        "road_id": "R2",
        "severity": "HIGH",
        "blocked": True,
        "timestamp": now(),
    }
    publish(producer, ROAD_INCIDENTS_TOPIC, event, event["incident_id"])
    return {"message": "Accident event published", "event": event}

@app.post("/api/incidents/clear")
def clear_incidents():
    for incident in state.snapshot()["incidents"]:
        event = {
            "incident_id": incident["incident_id"] + "-CLEARED",
            "type": "ROAD_CLEARED",
            "road_id": incident["road_id"],
            "severity": "LOW",
            "blocked": False,
            "timestamp": now(),
        }
        publish(producer, ROAD_INCIDENTS_TOPIC, event, event["incident_id"])
    return {"message": "Road-clear events published"}

@app.post("/api/decisions/replan")
def replan():
    snapshot = state.snapshot()
    decision = build_decision(snapshot["ambulance"], snapshot["roads"], snapshot["incidents"])
    decision["created_at"] = now()
    state.set_decision(decision)
    publish(producer, ROUTE_DECISIONS_TOPIC, decision, decision["ambulance_id"])
    if decision["status"] == "PENDING_APPROVAL":
        publish(producer, TRAFFIC_ACTIONS_TOPIC, {
            "action_id": f"ACTION-{int(time.time())}",
            "type": "SET_EMERGENCY_ROUTE",
            "ambulance_id": decision["ambulance_id"],
            "route": decision["route"],
            "created_at": now(),
        }, decision["ambulance_id"])
    return decision

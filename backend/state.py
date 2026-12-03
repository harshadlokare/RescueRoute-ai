from datetime import datetime, timezone
from threading import Lock

class CityState:
    def __init__(self):
        self.lock = Lock()
        self.roads = {}
        self.ambulance = {"ambulance_id": "AMB-01", "current_node": "A", "destination_node": "H1", "dispatched": False}
        self.incidents = {}
        self.latest_decision = None
        self.actions = []
        self.event_count = 0

    def update_road(self, event):
        with self.lock:
            road_id = event["road_id"]
            previous = self.roads.get(road_id, {})
            # Keep an active incident closure when fresh telemetry arrives.
            merged = dict(event)
            if previous.get("blocked") and previous.get("active_incident", False):
                merged["blocked"] = True
                merged["active_incident"] = True
            self.roads[road_id] = merged
            self.event_count += 1

    def update_incident(self, event):
        with self.lock:
            self.incidents[event["incident_id"]] = event
            rid = event.get("road_id")
            if rid in self.roads:
                self.roads[rid]["blocked"] = bool(event.get("blocked", False))
                self.roads[rid]["active_incident"] = bool(event.get("blocked", False))

    def update_ambulance(self, event):
        with self.lock:
            self.ambulance.update(event)

    def snapshot(self):
        with self.lock:
            return {
                "roads": {k: dict(v) for k, v in self.roads.items()},
                "ambulance": dict(self.ambulance),
                "incidents": [dict(v) for v in self.incidents.values()],
                "latest_decision": dict(self.latest_decision) if self.latest_decision else None,
                "actions": list(self.actions[-20:]),
                "event_count": self.event_count,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }

    def set_decision(self, decision):
        with self.lock:
            self.latest_decision = dict(decision)

    def add_action(self, action):
        with self.lock:
            self.actions.append(dict(action))

from backend.routing import shortest_route

def build_decision(ambulance: dict, road_states: dict, incidents: dict) -> dict:
    start = ambulance.get("current_node", "A")
    destination = ambulance.get("destination_node", "H1")
    route = shortest_route(start, destination, road_states)
    if not route["roads"]:
        return {
            "action": "NO_SAFE_ROUTE",
            "ambulance_id": ambulance.get("ambulance_id", "AMB-01"),
            "route": [],
            "eta_minutes": None,
            "priority_signals": [],
            "reason": "All available paths are blocked or disconnected.",
            "status": "REQUIRES_OPERATOR",
        }

    blocked = [rid for rid, state in road_states.items() if state.get("blocked")]
    incident_text = ", ".join(blocked) if blocked else "none"
    return {
        "action": "CREATE_EMERGENCY_CORRIDOR",
        "ambulance_id": ambulance.get("ambulance_id", "AMB-01"),
        "route": route["roads"],
        "route_nodes": route["nodes"],
        "eta_minutes": route["eta_minutes"],
        "priority_signals": [f"SIG-{node}" for node in route["nodes"][1:-1]],
        "reason": f"Selected the lowest estimated travel-time route using live road conditions. Blocked roads: {incident_text}.",
        "status": "PENDING_APPROVAL",
    }

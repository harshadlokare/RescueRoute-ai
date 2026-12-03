from backend.decision_engine import build_decision

def test_agent_selects_an_available_route():
    ambulance = {"ambulance_id": "AMB-01", "current_node": "A", "destination_node": "H1"}
    roads = {"R2": {"blocked": True, "congestion_pct": 100}}
    decision = build_decision(ambulance, roads, {})
    assert decision["action"] == "CREATE_EMERGENCY_CORRIDOR"
    assert "R2" not in decision["route"]
    assert decision["status"] == "PENDING_APPROVAL"

from backend.routing import shortest_route
from backend.city import ROADS

def test_route_exists_on_clear_city():
    result = shortest_route("A", "H1", {})
    assert result["roads"]
    assert result["nodes"][0] == "A"
    assert result["nodes"][-1] == "H1"

def test_blocked_road_is_not_used():
    conditions = {"R2": {"blocked": True, "congestion_pct": 100}}
    result = shortest_route("A", "H1", conditions)
    assert "R2" not in result["roads"]
    assert result["roads"]

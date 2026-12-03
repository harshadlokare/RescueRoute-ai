import heapq
from backend.city import ROADS, adjacency

def road_cost(road_id: str, conditions: dict) -> float:
    road = ROADS[road_id]
    state = conditions.get(road_id, {})
    if state.get("blocked", False):
        return float("inf")
    speed = max(5.0, float(state.get("average_speed_kmh", road.speed_limit_kmh)))
    congestion_penalty = float(state.get("congestion_pct", 0)) / 100.0
    # Travel-time estimate with a modest congestion penalty.
    return (road.length_km / speed) * 60.0 + congestion_penalty * 3.0

def shortest_route(start: str, destination: str, conditions: dict):
    graph = adjacency()
    queue = [(0.0, start, [])]
    best = {start: 0.0}
    while queue:
        cost, node, path = heapq.heappop(queue)
        if node == destination:
            return {"nodes": path + [node], "roads": _nodes_to_roads(path + [node]), "eta_minutes": round(cost, 2)}
        if cost > best.get(node, float("inf")):
            continue
        for neighbor, road_id in graph[node]:
            new_cost = cost + road_cost(road_id, conditions)
            if new_cost < best.get(neighbor, float("inf")):
                best[neighbor] = new_cost
                heapq.heappush(queue, (new_cost, neighbor, path + [node]))
    return {"nodes": [], "roads": [], "eta_minutes": None}

def _nodes_to_roads(nodes):
    graph = adjacency()
    roads = []
    for a, b in zip(nodes, nodes[1:]):
        roads.append(next(rid for neighbor, rid in graph[a] if neighbor == b))
    return roads

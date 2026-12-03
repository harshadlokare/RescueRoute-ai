from dataclasses import dataclass, asdict
from typing import Dict, List
import math

@dataclass(frozen=True)
class Road:
    road_id: str
    start: str
    end: str
    length_km: float
    speed_limit_kmh: float
    capacity: int

# Small connected city graph. The map UI uses these node coordinates.
NODES = {
    "A": {"x": 70, "y": 190, "label": "North"},
    "B": {"x": 230, "y": 190, "label": "Central"},
    "C": {"x": 390, "y": 190, "label": "East"},
    "D": {"x": 70, "y": 370, "label": "West"},
    "E": {"x": 230, "y": 370, "label": "Midtown"},
    "F": {"x": 390, "y": 370, "label": "South"},
    "H1": {"x": 530, "y": 280, "label": "City Hospital"},
}

ROADS: Dict[str, Road] = {
    "R1": Road("R1", "A", "B", 2.0, 50, 30),
    "R2": Road("R2", "B", "C", 2.2, 50, 30),
    "R3": Road("R3", "A", "D", 2.4, 40, 24),
    "R4": Road("R4", "D", "E", 1.8, 40, 24),
    "R5": Road("R5", "B", "E", 1.5, 35, 20),
    "R6": Road("R6", "C", "F", 2.0, 40, 24),
    "R7": Road("R7", "E", "F", 1.7, 40, 24),
    "R8": Road("R8", "C", "H1", 2.5, 45, 28),
    "R9": Road("R9", "F", "H1", 2.0, 45, 28),
    "R10": Road("R10", "E", "H1", 2.8, 35, 20),
    "R11": Road("R11", "D", "F", 3.0, 50, 30),
}

def road_payload(road: Road) -> dict:
    return asdict(road)

def adjacency():
    graph = {node: [] for node in NODES}
    for road in ROADS.values():
        graph[road.start].append((road.end, road.road_id))
        graph[road.end].append((road.start, road.road_id))
    return graph

def node_path_to_roads(nodes: List[str]) -> List[str]:
    graph = adjacency()
    result = []
    for a, b in zip(nodes, nodes[1:]):
        match = next((rid for neighbor, rid in graph[a] if neighbor == b), None)
        if match is None:
            raise ValueError(f"No road connects {a} to {b}")
        result.append(match)
    return result

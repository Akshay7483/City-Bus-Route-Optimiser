"""Graph routing algorithms implemented from scratch for DSA II.

1. Breadth-First Search (BFS): Finds the route with the fewest stops/edges.
2. Dijkstra's Algorithm: Finds the route with the minimum total distance (km).

No external graph or pathfinding libraries are used; both algorithms operate
directly on the BusGraph adjacency list using Python's standard deque and heapq.
"""

from __future__ import annotations

import heapq
from collections import deque
from typing import Dict, List, Optional

from graph import BusGraph


def _build_segments(graph: BusGraph, path: List[str]) -> List[dict]:
    """Build leg-by-leg route segments with stop names and edge weights."""
    segments: List[dict] = []
    for idx in range(len(path) - 1):
        src = path[idx]
        dst = path[idx + 1]
        weight = graph.get_edge_weight(src, dst)
        if weight is None:
            raise ValueError(f"Missing edge between '{src}' and '{dst}'.")
        segments.append(
            {
                "from": src,
                "from_name": graph.stops[src]["name"],
                "to": dst,
                "to_name": graph.stops[dst]["name"],
                "distance": round(weight, 3),
            }
        )
    return segments


def _reconstruct_path(parent: Dict[str, Optional[str]], end_id: str) -> List[str]:
    """Walk backwards through parent pointers from end_id to start_id."""
    path: List[str] = []
    current: Optional[str] = end_id
    while current is not None:
        path.append(current)
        current = parent.get(current)
    path.reverse()
    return path


def _validate_endpoints(graph: BusGraph, start_id: str, end_id: str) -> tuple[str, str]:
    """Normalize and verify both endpoints exist in the graph."""
    src = start_id.strip().upper()
    dst = end_id.strip().upper()
    if not src or not graph.has_stop(src):
        raise ValueError(f"Invalid starting bus stop: '{start_id}'.")
    if not dst or not graph.has_stop(dst):
        raise ValueError(f"Invalid destination bus stop: '{end_id}'.")
    return src, dst


def bfs_shortest_stops(graph: BusGraph, start_id: str, end_id: str) -> dict:
    """Find the route with the fewest stops (minimum edges) using BFS.

    Time Complexity: O(V + E)
    Space Complexity: O(V)
    """
    src, dst = _validate_endpoints(graph, start_id, end_id)

    if src == dst:
        stop = graph.stops[src]
        return {
            "algorithm": "BFS",
            "objective": "Fewest stops",
            "found": True,
            "path": [src],
            "stops": [stop],
            "segments": [],
            "stop_count": 1,
            "edge_count": 0,
            "total_distance": 0.0,
            "nodes_explored": 1,
            "trace": [f"Start and destination are the same stop ({src}: {stop['name']})."],
            "explanation": (
                "BFS starts and stops immediately because the source and destination "
                "are identical (0 edges, 0.0 km)."
            ),
        }

    queue: deque[str] = deque([src])
    visited = {src}
    parent: Dict[str, Optional[str]] = {src: None}
    level: Dict[str, int] = {src: 0}
    trace: List[str] = [f"Level 0: Enqueue start stop {src} ({graph.stops[src]['name']})."]
    nodes_explored = 0
    found = False

    while queue:
        current = queue.popleft()
        nodes_explored += 1
        current_lvl = level[current]

        if current == dst:
            found = True
            trace.append(
                f"Level {current_lvl}: Popped destination {dst} ({graph.stops[dst]['name']}); route found."
            )
            break

        discovered_here: List[str] = []
        for neighbor_id, _ in graph.adj[current]:
            if neighbor_id not in visited:
                visited.add(neighbor_id)
                parent[neighbor_id] = current
                level[neighbor_id] = current_lvl + 1
                queue.append(neighbor_id)
                discovered_here.append(neighbor_id)

        if discovered_here and len(trace) < 12:
            trace.append(
                f"Level {current_lvl + 1} from {current}: discovered {', '.join(discovered_here)}."
            )

    if not found:
        return {
            "algorithm": "BFS",
            "objective": "Fewest stops",
            "found": False,
            "path": [],
            "stops": [],
            "segments": [],
            "stop_count": 0,
            "edge_count": 0,
            "total_distance": None,
            "nodes_explored": nodes_explored,
            "trace": trace + [f"Queue exhausted without reaching {dst}."],
            "message": f"No bus route connects '{src}' to '{dst}'.",
            "explanation": (
                "BFS explored every reachable stop level by level from the start, "
                "but the destination lies in a disconnected component."
            ),
        }

    path = _reconstruct_path(parent, dst)
    segments = _build_segments(graph, path)
    total_distance = round(sum(seg["distance"] for seg in segments), 3)

    return {
        "algorithm": "BFS",
        "objective": "Fewest stops",
        "found": True,
        "path": path,
        "stops": [graph.stops[sid] for sid in path],
        "segments": segments,
        "stop_count": len(path),
        "edge_count": len(path) - 1,
        "total_distance": total_distance,
        "nodes_explored": nodes_explored,
        "trace": trace,
        "explanation": (
            f"BFS explored the graph level by level using a FIFO queue, ignoring road "
            f"distances during traversal. It reached {dst} in {len(path) - 1} hop(s) "
            f"({len(path)} stops) with a total distance of {total_distance} km."
        ),
    }


def dijkstra_shortest_distance(graph: BusGraph, start_id: str, end_id: str) -> dict:
    """Find the minimum-total-distance route using Dijkstra's algorithm.

    Uses a binary min-heap (heapq) to repeatedly settle the unvisited stop
    with the smallest known cumulative distance.

    Time Complexity: O((V + E) log V)
    Space Complexity: O(V + E)
    """
    src, dst = _validate_endpoints(graph, start_id, end_id)

    if src == dst:
        stop = graph.stops[src]
        return {
            "algorithm": "Dijkstra",
            "objective": "Shortest distance",
            "found": True,
            "path": [src],
            "stops": [stop],
            "segments": [],
            "stop_count": 1,
            "edge_count": 0,
            "total_distance": 0.0,
            "nodes_explored": 1,
            "trace": [f"Start and destination are the same stop ({src}: {stop['name']})."],
            "explanation": (
                "Dijkstra starts and stops immediately because the source and "
                "destination are identical (0.0 km)."
            ),
        }

    distances: Dict[str, float] = {sid: float("inf") for sid in graph.stops}
    distances[src] = 0.0
    parent: Dict[str, Optional[str]] = {src: None}
    settled = set()

    # Min-heap items: (cumulative_distance_km, stop_id)
    min_heap: List[tuple[float, str]] = [(0.0, src)]
    trace: List[str] = [f"Initialize dist[{src}] = 0.0 km, all other stops = inf."]
    nodes_explored = 0

    while min_heap:
        curr_dist, current = heapq.heappop(min_heap)

        if current in settled or curr_dist > distances[current]:
            continue

        settled.add(current)
        nodes_explored += 1

        if current == dst:
            trace.append(
                f"Popped minimum-distance destination {dst} at {round(curr_dist, 3)} km; shortest path finalized."
            )
            break

        relaxed: List[str] = []
        for neighbor_id, weight in graph.adj[current]:
            if neighbor_id in settled:
                continue
            candidate_dist = round(curr_dist + weight, 6)
            if candidate_dist < distances[neighbor_id]:
                distances[neighbor_id] = candidate_dist
                parent[neighbor_id] = current
                heapq.heappush(min_heap, (candidate_dist, neighbor_id))
                relaxed.append(f"{neighbor_id}={round(candidate_dist, 3)}km")

        if relaxed and len(trace) < 12:
            trace.append(
                f"Settled {current} ({round(curr_dist, 3)} km) -> relaxed {', '.join(relaxed)}."
            )

    if distances[dst] == float("inf"):
        return {
            "algorithm": "Dijkstra",
            "objective": "Shortest distance",
            "found": False,
            "path": [],
            "stops": [],
            "segments": [],
            "stop_count": 0,
            "edge_count": 0,
            "total_distance": None,
            "nodes_explored": nodes_explored,
            "trace": trace + [f"Min-heap exhausted; {dst} remains at distance inf."],
            "message": f"No bus route connects '{src}' to '{dst}'.",
            "explanation": (
                "Dijkstra expanded all reachable stops in increasing distance order, "
                "but the destination is unreachable."
            ),
        }

    path = _reconstruct_path(parent, dst)
    segments = _build_segments(graph, path)
    total_distance = round(distances[dst], 3)

    return {
        "algorithm": "Dijkstra",
        "objective": "Shortest distance",
        "found": True,
        "path": path,
        "stops": [graph.stops[sid] for sid in path],
        "segments": segments,
        "stop_count": len(path),
        "edge_count": len(path) - 1,
        "total_distance": total_distance,
        "nodes_explored": nodes_explored,
        "trace": trace,
        "explanation": (
            f"Dijkstra repeatedly picked the unsettled stop with the smallest cumulative "
            f"distance from the min-heap and relaxed outgoing edges. It found a "
            f"{total_distance} km route through {len(path)} stops ({len(path) - 1} hops)."
        ),
    }

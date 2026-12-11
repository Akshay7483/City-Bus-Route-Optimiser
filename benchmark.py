"""Execution-time benchmarking and algorithm comparison utilities.

Uses Python's high-resolution time.perf_counter() over multiple trials to
produce reliable, non-hardcoded execution-time metrics for BFS and Dijkstra.
"""

from __future__ import annotations

import time
from typing import Callable, Dict, List

from algorithms import bfs_shortest_stops, dijkstra_shortest_distance
from graph import BusGraph


def measure_algorithm(
    algorithm_fn: Callable[[BusGraph, str, str], dict],
    graph: BusGraph,
    start_id: str,
    end_id: str,
    trials: int = 100,
) -> dict:
    """Run an algorithm multiple times and return timing statistics."""
    if trials < 1:
        raise ValueError("Number of trials must be at least 1.")

    trial_times_ms: List[float] = []
    last_result: dict = {}

    for _ in range(trials):
        t0 = time.perf_counter()
        last_result = algorithm_fn(graph, start_id, end_id)
        t1 = time.perf_counter()
        trial_times_ms.append((t1 - t0) * 1000.0)

    total_ms = sum(trial_times_ms)
    avg_ms = total_ms / trials
    min_ms = min(trial_times_ms)
    max_ms = max(trial_times_ms)

    return {
        "result": last_result,
        "trials": trials,
        "avg_time_ms": round(avg_ms, 6),
        "avg_time_us": round(avg_ms * 1000.0, 3),
        "min_time_ms": round(min_ms, 6),
        "max_time_ms": round(max_ms, 6),
        "total_time_ms": round(total_ms, 6),
        "sample_trial_us": [round(t * 1000.0, 3) for t in trial_times_ms[:20]],
    }


def _explain_route_difference(bfs_res: dict, dijk_res: dict) -> str:
    """Generate a clear explanation of why BFS and Dijkstra agree or differ."""
    if not bfs_res["found"] and not dijk_res["found"]:
        return (
            "Both algorithms agree that no route exists because the destination "
            "stop is disconnected from the starting stop."
        )

    if bfs_res["path"] == dijk_res["path"]:
        return (
            "For this pair of stops, the route with the fewest stops also happens "
            "to have the shortest total distance, so both algorithms return the "
            "exact same path."
        )

    stop_diff = dijk_res["stop_count"] - bfs_res["stop_count"]
    dist_diff = round(bfs_res["total_distance"] - dijk_res["total_distance"], 3)
    return (
        f"BFS chose a path with {stop_diff} fewer stop(s) ({bfs_res['stop_count']} vs "
        f"{dijk_res['stop_count']} stops) by taking higher-weight express/bypass links, "
        f"costing {dist_diff} km extra ({bfs_res['total_distance']} km vs "
        f"{dijk_res['total_distance']} km). Dijkstra accepted more intermediate stops "
        f"because their combined road distances add up to a shorter total distance."
    )


def run_comparison_benchmark(
    graph: BusGraph,
    start_id: str,
    end_id: str,
    trials: int = 100,
) -> dict:
    """Run and benchmark BFS and Dijkstra on the same source and destination."""
    bfs_bench = measure_algorithm(bfs_shortest_stops, graph, start_id, end_id, trials=trials)
    dijk_bench = measure_algorithm(
        dijkstra_shortest_distance, graph, start_id, end_id, trials=trials
    )

    bfs_res = bfs_bench["result"]
    dijk_res = dijk_bench["result"]
    stats = graph.get_stats()

    bfs_avg_us = bfs_bench["avg_time_us"]
    dijk_avg_us = dijk_bench["avg_time_us"]
    speed_ratio = round(dijk_avg_us / bfs_avg_us, 2) if bfs_avg_us > 0 else 1.0

    comparison_table = [
        {
            "parameter": "Algorithm objective",
            "bfs": "Fewest stops",
            "dijkstra": "Shortest distance",
        },
        {
            "parameter": "Route",
            "bfs": " -> ".join(bfs_res["path"]) if bfs_res["found"] else "No route found",
            "dijkstra": " -> ".join(dijk_res["path"]) if dijk_res["found"] else "No route found",
        },
        {
            "parameter": "Number of stops",
            "bfs": bfs_res["stop_count"] if bfs_res["found"] else "N/A",
            "dijkstra": dijk_res["stop_count"] if dijk_res["found"] else "N/A",
        },
        {
            "parameter": "Total distance",
            "bfs": f"{bfs_res['total_distance']} km" if bfs_res["found"] else "N/A",
            "dijkstra": f"{dijk_res['total_distance']} km" if dijk_res["found"] else "N/A",
        },
        {
            "parameter": "Execution time",
            "bfs": f"{bfs_bench['avg_time_ms']:.4f} ms ({bfs_avg_us:.2f} us avg over {trials} trials)",
            "dijkstra": f"{dijk_bench['avg_time_ms']:.4f} ms ({dijk_avg_us:.2f} us avg over {trials} trials)",
        },
        {
            "parameter": "Time complexity",
            "bfs": "O(V + E)",
            "dijkstra": "O((V + E) log V) with a binary heap",
        },
    ]

    return {
        "source": graph.get_stop(start_id),
        "destination": graph.get_stop(end_id),
        "trials": trials,
        "graph_stats": stats,
        "bfs": {
            **bfs_res,
            "timing": {
                "avg_time_ms": bfs_bench["avg_time_ms"],
                "avg_time_us": bfs_bench["avg_time_us"],
                "min_time_ms": bfs_bench["min_time_ms"],
                "max_time_ms": bfs_bench["max_time_ms"],
                "total_time_ms": bfs_bench["total_time_ms"],
                "sample_trial_us": bfs_bench["sample_trial_us"],
            },
        },
        "dijkstra": {
            **dijk_res,
            "timing": {
                "avg_time_ms": dijk_bench["avg_time_ms"],
                "avg_time_us": dijk_bench["avg_time_us"],
                "min_time_ms": dijk_bench["min_time_ms"],
                "max_time_ms": dijk_bench["max_time_ms"],
                "total_time_ms": dijk_bench["total_time_ms"],
                "sample_trial_us": dijk_bench["sample_trial_us"],
            },
        },
        "comparison_table": comparison_table,
        "analysis": {
            "routes_differ": bfs_res["path"] != dijk_res["path"],
            "speed_ratio": speed_ratio,
            "difference_explanation": _explain_route_difference(bfs_res, dijk_res),
            "complexity": {
                "bfs": {
                    "time": "O(V + E)",
                    "space": "O(V)",
                    "reason": (
                        "Each vertex is enqueued/dequeued at most once and each edge is "
                        "examined at most twice in an undirected graph."
                    ),
                },
                "dijkstra": {
                    "time": "O((V + E) log V)",
                    "space": "O(V + E)",
                    "reason": (
                        "Each vertex is popped and settled with O(log V) heap work, and "
                        "each edge relaxation can push an updated distance onto the binary heap."
                    ),
                },
            },
        },
    }

"""Independent unit tests for BusGraph, BFS, Dijkstra, and Bengaluru BMTC data."""

from __future__ import annotations

import pytest

from algorithms import bfs_shortest_stops, dijkstra_shortest_distance
from benchmark import run_comparison_benchmark
from graph import BusGraph, create_bmtc_graph


def _build_diamond_trap_graph() -> BusGraph:
    """Create a small graph where fewest stops != shortest distance."""
    g = BusGraph()
    g.add_stop("A", "Central", 12.97, 77.59)
    g.add_stop("B", "Market", 12.98, 77.58)
    g.add_stop("C", "Park", 12.99, 77.59)
    g.add_stop("D", "University", 13.00, 77.60)
    g.add_stop("Z", "Isolated Depot", 12.95, 77.63)

    g.add_edge("A", "D", 12.0)
    g.add_edge("A", "B", 2.0)
    g.add_edge("B", "C", 3.0)
    g.add_edge("C", "D", 2.0)
    return g


def test_bfs_optimizes_fewest_stops():
    g = _build_diamond_trap_graph()
    res = bfs_shortest_stops(g, "A", "D")
    assert res["found"] is True
    assert res["path"] == ["A", "D"]
    assert res["edge_count"] == 1
    assert res["stop_count"] == 2
    assert res["total_distance"] == 12.0


def test_dijkstra_optimizes_shortest_distance():
    g = _build_diamond_trap_graph()
    res = dijkstra_shortest_distance(g, "A", "D")
    assert res["found"] is True
    assert res["path"] == ["A", "B", "C", "D"]
    assert res["edge_count"] == 3
    assert res["stop_count"] == 4
    assert res["total_distance"] == 7.0


@pytest.mark.parametrize(
    "source_id,dest_id,expect_divergence",
    [
        ("ZL5YEBLN", "UGBHYI8G", True),   # Majestic -> Shivajinagar
        ("ZL5YEBLN", "F8AD3SAA", True),   # Majestic -> Electronic City
        ("QIH5MR2N", "HQZ3M3MM", True),   # Silk Board -> Koramangala BDA Complex
        ("FLYXT6BB", "BV2HA4S7", True),   # Indiranagar -> Whitefield
        ("XWQXIHV7", "ROJZWITR", False),  # Hebbal -> Yeshwanthpur
        ("L5OBP0F6", "RIPACSTV", False),  # Banashankari -> Jayanagar
    ],
)
def test_bmtc_bengaluru_corridors(source_id, dest_id, expect_divergence):
    g = create_bmtc_graph()
    bfs = bfs_shortest_stops(g, source_id, dest_id)
    dijk = dijkstra_shortest_distance(g, source_id, dest_id)

    assert bfs["found"] is True
    assert dijk["found"] is True
    assert bfs["stop_count"] <= dijk["stop_count"]
    assert dijk["total_distance"] <= bfs["total_distance"]
    if expect_divergence:
        assert bfs["path"] != dijk["path"]


def test_same_source_and_destination():
    g = create_bmtc_graph()
    bfs = bfs_shortest_stops(g, "ZL5YEBLN", "ZL5YEBLN")
    dijk = dijkstra_shortest_distance(g, "ZL5YEBLN", "ZL5YEBLN")

    for res in (bfs, dijk):
        assert res["found"] is True
        assert res["path"] == ["ZL5YEBLN"]
        assert res["stop_count"] == 1
        assert res["edge_count"] == 0
        assert res["total_distance"] == 0.0


def test_disconnected_bus_stop():
    g = _build_diamond_trap_graph()
    bfs = bfs_shortest_stops(g, "A", "Z")
    dijk = dijkstra_shortest_distance(g, "A", "Z")

    assert bfs["found"] is False
    assert dijk["found"] is False
    assert bfs["path"] == []
    assert dijk["path"] == []


def test_invalid_bus_stops_raise_value_error():
    g = create_bmtc_graph()
    with pytest.raises(ValueError):
        bfs_shortest_stops(g, "INVALID", "UGBHYI8G")
    with pytest.raises(ValueError):
        dijkstra_shortest_distance(g, "ZL5YEBLN", "NOPE")


def test_graph_validation_and_route_metadata():
    g = create_bmtc_graph()
    stats = g.get_stats()
    assert stats["total_stops"] == 390
    assert stats["total_connections"] == 471
    assert stats["total_routes"] == 25

    with pytest.raises(ValueError):
        g.add_stop("ZL5YEBLN", "Duplicate Majestic")
    with pytest.raises(ValueError):
        g.add_edge("ZL5YEBLN", "ZL5YEBLN", 2.0)
    with pytest.raises(ValueError):
        g.add_edge("ZL5YEBLN", "UGBHYI8G", -1.5)


def test_benchmark_returns_real_timings_on_bmtc():
    g = create_bmtc_graph()
    report = run_comparison_benchmark(g, "ZL5YEBLN", "F8AD3SAA", trials=25)
    assert report["trials"] == 25
    assert report["bfs"]["timing"]["avg_time_ms"] >= 0.0
    assert report["dijkstra"]["timing"]["avg_time_ms"] >= 0.0
    assert len(report["comparison_table"]) == 6
    assert report["analysis"]["routes_differ"] is True

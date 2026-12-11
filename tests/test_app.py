"""Integration tests for the Flask backend APIs with Bengaluru BMTC data."""

from __future__ import annotations

import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_homepage_renders(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"City Bus Route Optimiser" in resp.data
    assert b"Bengaluru BMTC" in resp.data


def test_get_network_api(client):
    resp = client.get("/api/network")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["stats"]["total_stops"] == 390
    assert data["stats"]["total_connections"] == 471
    assert data["stats"]["total_routes"] == 25
    assert "ZL5YEBLN" in data["adjacency"]


def test_find_route_api_majestic_to_ecity(client):
    resp = client.post(
        "/api/route",
        json={"source": "ZL5YEBLN", "destination": "F8AD3SAA", "trials": 20},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["bfs"]["found"] is True
    assert data["dijkstra"]["found"] is True
    assert data["analysis"]["routes_differ"] is True
    assert len(data["comparison_table"]) == 6


def test_find_route_api_invalid_stop(client):
    invalid = client.post(
        "/api/route",
        json={"source": "BAD", "destination": "UGBHYI8G", "trials": 10},
    )
    assert invalid.status_code == 400
    assert "error" in invalid.get_json()


def test_add_stop_connection_search_and_reset(client):
    add_stop = client.post(
        "/api/stops",
        json={
            "id": "BMTC_TEST",
            "name": "Custom Bengaluru Depot",
            "lat": 12.9716,
            "lng": 77.5946,
            "zone": "Central",
        },
    )
    assert add_stop.status_code == 201

    search = client.get("/api/stops?q=Custom+Bengaluru+Depot")
    assert search.status_code == 200
    assert len(search.get_json()["stops"]) == 1

    # Disconnected newly added stop should return found=False
    unreach = client.post(
        "/api/route",
        json={"source": "ZL5YEBLN", "destination": "BMTC_TEST", "trials": 5},
    )
    assert unreach.status_code == 200
    assert unreach.get_json()["bfs"]["found"] is False

    add_edge = client.post(
        "/api/connections",
        json={"source": "BMTC_TEST", "destination": "ZL5YEBLN", "distance": 1.5},
    )
    assert add_edge.status_code == 201

    route = client.post(
        "/api/route",
        json={"source": "ZL5YEBLN", "destination": "BMTC_TEST", "trials": 5},
    )
    assert route.status_code == 200
    assert route.get_json()["bfs"]["found"] is True

    reset = client.post("/api/network/reset")
    assert reset.status_code == 200
    assert reset.get_json()["stats"]["total_stops"] == 390

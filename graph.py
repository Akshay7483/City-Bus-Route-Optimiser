"""Weighted graph representation for the City Bus Route Optimiser.

Implements an undirected weighted graph using an Adjacency List so that
graph algorithms (BFS and Dijkstra) operate on O(V + E) memory and traverse
only actual road connections.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from bus_data import BMTC_CONNECTIONS, BMTC_ROUTES, BMTC_STOPS


class BusGraph:
    """Undirected weighted graph representing bus stops and road distances."""

    def __init__(self) -> None:
        # Maps stop_id -> stop metadata dictionary.
        self.stops: Dict[str, dict] = {}
        # Adjacency list: maps stop_id -> list of (neighbor_id, distance_km).
        self.adj: Dict[str, List[Tuple[str, float]]] = {}
        # Optional BMTC route numbers per undirected edge pair (a, b).
        self.edge_routes: Dict[Tuple[str, str], List[str]] = {}

    def add_stop(
        self,
        stop_id: str,
        name: str,
        lat: float = 0.0,
        lng: float = 0.0,
        zone: str = "General",
    ) -> dict:
        """Add a new bus stop vertex to the graph."""
        clean_id = stop_id.strip().upper()
        clean_name = name.strip()

        if not clean_id:
            raise ValueError("Bus stop ID cannot be empty.")
        if not clean_name:
            raise ValueError("Bus stop name cannot be empty.")
        if clean_id in self.stops:
            raise ValueError(f"Bus stop '{clean_id}' already exists.")

        stop_record = {
            "id": clean_id,
            "name": clean_name,
            "lat": float(lat),
            "lng": float(lng),
            "zone": zone.strip() or "General",
        }
        self.stops[clean_id] = stop_record
        self.adj[clean_id] = []
        return stop_record

    def add_edge(
        self,
        source_id: str,
        dest_id: str,
        distance: float,
        bidirectional: bool = True,
        routes: Optional[List[str]] = None,
    ) -> dict:
        """Add a weighted bus connection between two existing stops."""
        src = source_id.strip().upper()
        dst = dest_id.strip().upper()

        if src not in self.stops:
            raise ValueError(f"Source stop '{src}' does not exist.")
        if dst not in self.stops:
            raise ValueError(f"Destination stop '{dst}' does not exist.")
        if src == dst:
            raise ValueError("Source and destination stops cannot be the same.")

        weight = round(float(distance), 3)
        if weight <= 0:
            raise ValueError("Distance must be greater than 0 km.")

        # Prevent duplicate parallel edges between the same two stops.
        for neighbor_id, _ in self.adj[src]:
            if neighbor_id == dst:
                raise ValueError(f"Connection between '{src}' and '{dst}' already exists.")

        self.adj[src].append((dst, weight))
        if bidirectional:
            self.adj[dst].append((src, weight))

        pair = tuple(sorted((src, dst)))
        self.edge_routes[pair] = sorted(set(routes or []))

        return {
            "source": src,
            "destination": dst,
            "distance": weight,
            "routes": self.edge_routes[pair],
        }

    def has_stop(self, stop_id: str) -> bool:
        """Return True if the stop ID exists in the graph."""
        return stop_id.strip().upper() in self.stops

    def get_stop(self, stop_id: str) -> Optional[dict]:
        """Return stop metadata for a given ID, or None if not found."""
        return self.stops.get(stop_id.strip().upper())

    def get_neighbors(self, stop_id: str) -> List[Tuple[str, float]]:
        """Return adjacent (neighbor_id, distance_km) pairs for a stop."""
        key = stop_id.strip().upper()
        if key not in self.adj:
            raise ValueError(f"Bus stop '{key}' does not exist.")
        return list(self.adj[key])

    def get_edge_weight(self, source_id: str, dest_id: str) -> Optional[float]:
        """Return the direct distance between two stops, or None if unconnected."""
        src = source_id.strip().upper()
        dst = dest_id.strip().upper()
        for neighbor_id, weight in self.adj.get(src, []):
            if neighbor_id == dst:
                return weight
        return None

    def get_all_stops(self) -> List[dict]:
        """Return all bus stops sorted by stop ID."""
        return [self.stops[sid] for sid in sorted(self.stops.keys())]

    def get_all_edges(self) -> List[dict]:
        """Return a deduplicated list of undirected connections."""
        seen = set()
        edges: List[dict] = []
        for src in sorted(self.adj.keys()):
            for dst, weight in self.adj[src]:
                pair = tuple(sorted((src, dst)))
                if pair in seen:
                    continue
                seen.add(pair)
                edges.append(
                    {
                        "source": src,
                        "source_name": self.stops[src]["name"],
                        "destination": dst,
                        "destination_name": self.stops[dst]["name"],
                        "distance": weight,
                        "routes": self.edge_routes.get(pair, []),
                    }
                )
        return edges

    def search_stops(self, query: str) -> List[dict]:
        """Search stops by ID, name, or zone (case-insensitive)."""
        term = query.strip().lower()
        if not term:
            return self.get_all_stops()
        return [
            stop
            for stop in self.get_all_stops()
            if term in stop["id"].lower()
            or term in stop["name"].lower()
            or term in stop["zone"].lower()
        ]

    def to_adjacency_dict(self) -> Dict[str, List[dict]]:
        """Return a structured adjacency-list view for UI inspection."""
        return {
            sid: [
                {
                    "neighbor_id": nbr,
                    "neighbor_name": self.stops[nbr]["name"],
                    "distance": weight,
                }
                for nbr, weight in self.adj[sid]
            ]
            for sid in sorted(self.adj.keys())
        }

    def get_stats(self) -> dict:
        """Return summary graph counts: vertices (V), edges (E), and routes."""
        return {
            "total_stops": len(self.stops),
            "total_connections": len(self.get_all_edges()),
            "total_routes": len(BMTC_ROUTES),
        }


def create_bmtc_graph() -> BusGraph:
    """Build and return a BusGraph populated with the Bengaluru BMTC dataset."""
    graph = BusGraph()
    for stop in BMTC_STOPS:
        graph.add_stop(
            stop_id=stop["id"],
            name=stop["name"],
            lat=stop["lat"],
            lng=stop["lng"],
            zone=stop.get("zone", "Bengaluru"),
        )
    for conn in BMTC_CONNECTIONS:
        graph.add_edge(
            conn["source"],
            conn["destination"],
            conn["distance"],
            bidirectional=True,
            routes=conn.get("routes"),
        )
    return graph


def create_sample_graph() -> BusGraph:
    """Compatibility alias returning the configured BMTC bus graph."""
    return create_bmtc_graph()

"""Flask web application for City Bus Route Optimiser (DSA II)."""

from __future__ import annotations

from flask import Flask, jsonify, render_template, request

from benchmark import run_comparison_benchmark
from bus_data import DATASET_INFO
from graph import BusGraph, create_sample_graph


def create_app(initial_graph: BusGraph | None = None) -> Flask:
    """Create and configure the Flask application instance."""
    app = Flask(__name__)
    app.config["GRAPH"] = initial_graph if initial_graph is not None else create_sample_graph()

    def get_graph() -> BusGraph:
        return app.config["GRAPH"]

    @app.route("/")
    def index():
        """Render the main City Bus Route Optimiser web application."""
        graph = get_graph()
        return render_template(
            "index.html",
            stats=graph.get_stats(),
            dataset_info=DATASET_INFO,
        )

    @app.route("/api/network", methods=["GET"])
    def api_get_network():
        """Return all stops, edges, adjacency list, and graph stats."""
        graph = get_graph()
        return jsonify(
            {
                "dataset_info": DATASET_INFO,
                "stats": graph.get_stats(),
                "stops": graph.get_all_stops(),
                "edges": graph.get_all_edges(),
                "adjacency": graph.to_adjacency_dict(),
            }
        )

    @app.route("/api/stops", methods=["GET"])
    def api_search_stops():
        """Search bus stops by ID, name, or zone."""
        query = request.args.get("q", "")
        graph = get_graph()
        return jsonify({"stops": graph.search_stops(query)})

    @app.route("/api/stops", methods=["POST"])
    def api_add_stop():
        """Add a new bus stop vertex to the graph."""
        payload = request.get_json(silent=True) or {}
        graph = get_graph()
        try:
            stop_id = str(payload.get("id", ""))
            name = str(payload.get("name", ""))
            lat = float(payload.get("lat", 12.975))
            lng = float(payload.get("lng", 77.600))
            zone = str(payload.get("zone", "Custom"))
            stop = graph.add_stop(stop_id=stop_id, name=name, lat=lat, lng=lng, zone=zone)
        except (ValueError, TypeError) as exc:
            return jsonify({"error": str(exc)}), 400

        return (
            jsonify(
                {
                    "message": f"Added bus stop '{stop['id']} - {stop['name']}'.",
                    "stop": stop,
                    "stats": graph.get_stats(),
                }
            ),
            201,
        )

    @app.route("/api/connections", methods=["POST"])
    def api_add_connection():
        """Add a new weighted edge between two bus stops."""
        payload = request.get_json(silent=True) or {}
        graph = get_graph()
        try:
            source = str(payload.get("source", ""))
            destination = str(payload.get("destination", ""))
            distance = float(payload.get("distance", 0))
            edge = graph.add_edge(source, destination, distance, bidirectional=True)
        except (ValueError, TypeError) as exc:
            return jsonify({"error": str(exc)}), 400

        return (
            jsonify(
                {
                    "message": (
                        f"Added connection {edge['source']} <-> {edge['destination']} "
                        f"({edge['distance']} km)."
                    ),
                    "edge": edge,
                    "stats": graph.get_stats(),
                }
            ),
            201,
        )

    @app.route("/api/network/reset", methods=["POST"])
    def api_reset_network():
        """Reset the in-memory graph back to the sample dataset."""
        app.config["GRAPH"] = create_sample_graph()
        graph = get_graph()
        return jsonify(
            {
                "message": "Network reset to the Bengaluru BMTC dataset.",
                "stats": graph.get_stats(),
            }
        )

    @app.route("/api/route", methods=["POST"])
    def api_find_route():
        """Execute BFS and Dijkstra, measure timing, and return comparison."""
        payload = request.get_json(silent=True) or {}
        source = str(payload.get("source", "")).strip()
        destination = str(payload.get("destination", "")).strip()

        try:
            trials = int(payload.get("trials", 100))
        except (ValueError, TypeError):
            return jsonify({"error": "Trials must be an integer."}), 400

        if trials < 1 or trials > 2000:
            return jsonify({"error": "Trials must be between 1 and 2000."}), 400

        graph = get_graph()
        try:
            report = run_comparison_benchmark(graph, source, destination, trials=trials)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400

        return jsonify(report)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)

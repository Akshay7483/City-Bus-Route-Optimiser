# City Bus Route Optimiser — PPT Presentation Outline

A ready-to-build 12-slide presentation structure for college evaluation.

---

### Slide 1: Title Slide
- **Title:** City Bus Route Optimiser
- **Subtitle:** Comparative Analysis of BFS and Dijkstra's Algorithm on Weighted Graphs (DSA II)
- **Details:** Student Name, Roll No., BTech CSE, Guide Name, Academic Year

### Slide 2: Introduction & Motivation
- Public transit passengers often choose between **fewer stops** (express) and **shorter distance** (local roads).
- Graphs naturally model bus networks: Stops = Vertices ($V$), Roads = Edges ($E$), Kilometres = Weights ($w$).

### Slide 3: Problem Statement & Objectives
- Build an interactive web app modelling a city bus network via an **Adjacency List**.
- Implement **BFS** and **Dijkstra** manually from scratch in Python.
- Compare routes, stop counts, distances, and real `perf_counter()` execution times.

### Slide 4: Why Adjacency List?
- Comparison table: Adjacency Matrix ($O(V^2)$ space) vs Adjacency List ($O(V + E)$ space).
- City bus networks are sparse, so Adjacency List saves memory and speeds up neighbor iteration.

### Slide 5: System Architecture & Tech Stack
- Diagram of 3 layers: Frontend (`HTML/CSS/JS`, `SVG`, `Leaflet.js`, `Chart.js`) $\rightarrow$ Flask Backend (`app.py`) $\rightarrow$ DSA Core (`graph.py`, `algorithms.py`, `benchmark.py`, `bus_data.py`).

### Slide 6: Algorithm 1 — Breadth-First Search (BFS)
- Uses a **FIFO Queue** (`collections.deque`), explores level by level.
- Ignores weights during search; minimizes hop count.
- Complexity: Time $O(V + E)$, Space $O(V)$.

### Slide 7: Algorithm 2 — Dijkstra's Algorithm
- Uses a **Binary Min-Heap** (`heapq`), settles minimum cumulative distance node.
- Relaxes edges using road weights in km.
- Complexity: Time $O((V + E) \log V)$, Space $O(V + E)$.

### Slide 8: Live Example — Why BFS and Dijkstra Differ (`S01 -> S15`)
- Show the two routes side by side:
  - **BFS:** `S01 -> S06 -> S15` (**3 stops / 2 hops**, **11.3 km**)
  - **Dijkstra:** `S01 -> S02 -> S03 -> S05 -> S07 -> S15` (**6 stops / 5 hops**, **7.4 km**)

### Slide 9: Key Application Features
- Route Finder & Comparison Table
- Dual Route Visualisation (Offline SVG Graph + Leaflet Map)
- Bus Network Manager (Add Stop, Add Edge, Live Adjacency List Search)

### Slide 10: Performance Benchmarking & Results
- Show Chart.js screenshot comparing average execution times (`µs`) across 100 trials.
- Discuss why BFS has lower constant-factor overhead than min-heap operations.

### Slide 11: Testing Summary
- Highlight edge cases verified by `pytest` (`14/14` tests passing):
  - Hop vs distance divergence, same source & destination, disconnected stops (`S16`), invalid inputs, graph validation, and Flask API checks.

### Slide 12: Limitations, Future Scope & Conclusion
- **Future Scope:** Real GTFS feeds, A* heuristic routing, persistent SQLite database, traffic weights.
- **Conclusion:** Demonstrates real-world trade-offs between unweighted and weighted shortest-path algorithms.

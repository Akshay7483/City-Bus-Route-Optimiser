# City Bus Route Optimiser — Academic Project Report (DSA II)

---

## 1. Abstract

Urban public transport passengers frequently face a trade-off when planning bus journeys: taking an express corridor with fewer stops versus taking a multi-stop inner-city route that covers a shorter total road distance. **City Bus Route Optimiser** is a lightweight web application built in Python and Flask that models a city bus network as an undirected weighted graph stored via an **Adjacency List**. The system implements **Breadth-First Search (BFS)** and **Dijkstra's Algorithm** completely from scratch to solve these two distinct optimisation objectives—minimum bus stops and minimum total distance (km)—and compares their actual route outputs, step-by-step traversals, and multi-trial execution times using `time.perf_counter()`, interactive SVG/Leaflet visualisations, and Chart.js analytics.

---

## 2. Introduction

Graphs are among the most versatile non-linear data structures in computer science, capable of modelling road networks, airline routes, social networks, and communication topologies. In Data Structures and Algorithms II (DSA II), shortest-path algorithms demonstrate how choosing the right data structure and traversal strategy directly determines whether an application optimises **hop count** or **cumulative edge weight**. This project bridges classroom graph theory and real-world software engineering by wrapping manual Python graph algorithms inside a responsive Flask web interface.

---

## 3. Problem Statement

Given a city bus transportation network consisting of bus stops and bidirectional road connections with known distances in kilometres, commuters and transit analysts need a system that can:
1. Find the route with the **fewest intermediate bus stops** between any two stops.
2. Find the route with the **shortest total travel distance** in kilometres between the same two stops.
3. Empirically measure and compare both algorithms on route quality and execution time, while supporting dynamic additions to stops and connections.

---

## 4. Objectives

- Model a city bus network as a weighted graph using an **Adjacency List** (`O(V + E)` memory).
- Implement **BFS** (FIFO Queue) and **Dijkstra's Algorithm** (Binary Min-Heap) manually without external graph libraries.
- Prove practically and theoretically why BFS minimises edges whereas Dijkstra minimises total distance.
- Measure real execution time over multiple trials using Python's `time.perf_counter()`.
- Build a responsive web interface featuring a Route Finder, Comparison Table, Dual Route Visualisation (SVG + Leaflet.js), Network Manager, and Chart.js Performance Analysis.

---

## 5. Existing System

Conventional transit route lookup tools either:
- Provide black-box results without explaining *why* a path was chosen or which optimisation criterion was used.
- Require heavy external routing engines or proprietary map APIs, making them unsuitable for beginner-friendly DSA II academic demonstration.
- Do not let students inspect the underlying Adjacency List, add test stops/edges live, or compare BFS and Dijkstra side by side on the exact same graph.

---

## 6. Proposed System

The **City Bus Route Optimiser** provides:
- **Modular Python Architecture:** Clean separation between dataset (`bus_data.py`), graph structure (`graph.py`), algorithms (`algorithms.py`), benchmarking (`benchmark.py`), and Flask web server (`app.py`).
- **Dual-Objective Routing:** Computes BFS and Dijkstra simultaneously for every user query.
- **Educational Transparency:** Displays step-by-step level traversal (BFS) and min-heap relaxation traces (Dijkstra), plus a live Adjacency List viewer.
- **Reliable Offline + Online Visualisation:** Built-in SVG topology renderer alongside optional Leaflet.js OpenStreetMap mapping.

---

## 7. System Architecture

```text
+-------------------------------------------------------------------+
|                     Presentation Layer (Browser)                  |
|    HTML5 / CSS3 / Vanilla JS  |  SVG Graph  |  Leaflet  | Chart.js|
+---------------------------------+---------------------------------+
                                  | REST JSON & HTML (HTTP)
                                  v
+-------------------------------------------------------------------+
|                   Application Layer (app.py - Flask)              |
|     GET /   |   GET/POST /api/stops   |   POST /api/connections   |
|     GET /api/network   |   POST /api/route   |  POST /api/reset   |
+--------+------------------------+------------------------+--------+
         |                        |                        |
         v                        v                        v
+----------------+      +------------------+      +-----------------+
|   graph.py     | <--- |  algorithms.py   | <--- |  benchmark.py   |
| Adjacency List |      | Manual BFS &     |      | perf_counter()  |
| BusGraph Class |      | Manual Dijkstra  |      | Multi-trial avg |
+--------+-------+      +------------------+      +-----------------+
         |
         v
+-------------------------------------------------------------------+
|                     Data Layer (bus_data.py)                      |
|      Sample City Bus Network (16 Stops, 27 Weighted Edges)        |
+-------------------------------------------------------------------+
```

---

## 8. Graph Representation

The bus network is represented as an **undirected weighted graph** $G = (V, E)$ using an **Adjacency List** (`BusGraph.adj` in `graph.py`):
- `self.stops`: Dictionary mapping `stop_id` $\rightarrow$ `{id, name, lat, lng, zone}`.
- `self.adj`: Dictionary mapping `stop_id` $\rightarrow$ list of `(neighbor_id, distance_km)` tuples.

**Why Adjacency List over Adjacency Matrix?**
An Adjacency Matrix requires $O(V^2)$ space even when most stop pairs have no direct road. Because city bus networks are sparse ($|E| \ll |V|^2$), an Adjacency List uses only $O(V + E)$ space and lets BFS/Dijkstra iterate strictly over actual connected neighbors.

---

## 9. BFS Algorithm Explanation

**Breadth-First Search (BFS)** traverses the graph **level by level** starting from the source stop `src`:
1. Push `src` into a FIFO queue (`collections.deque`) and mark it `visited`.
2. Repeatedly pop the front stop `u`.
3. Inspect each unvisited neighbor `v` of `u`, mark `v` visited, record `parent[v] = u`, and enqueue `v`.
4. Stop immediately when `dst` is popped (or discovered), then walk `parent` pointers backward to reconstruct the path.

Because all stops at hop distance $k$ are explored before any stop at hop distance $k + 1$, the first time `dst` is reached is guaranteed to use the **minimum number of edges (fewest bus stops)**. Edge weights are ignored during traversal and summed only afterward to report total kilometres.

---

## 10. Dijkstra Algorithm Explanation

**Dijkstra's Algorithm** finds the **minimum total distance** path for graphs with non-negative edge weights:
1. Initialize `distances[src] = 0.0` and `distances[v] = infinity` for every other stop `v`.
2. Push `(0.0, src)` onto a binary min-heap (`heapq`).
3. Pop the unsettled stop `u` with the smallest cumulative distance `curr_dist`.
4. If `u == dst`, stop—`dst` is now settled with its guaranteed shortest distance.
5. Otherwise, for each neighbor `(v, weight)`, compute `candidate = curr_dist + weight`. If `candidate < distances[v]`, update `distances[v]`, set `parent[v] = u`, and push `(candidate, v)` onto the heap.

Because all edge weights are positive, no future path through larger-distance nodes can ever produce a shorter path to an already settled node.

---

## 11. Algorithm Pseudocode

### BFS (Fewest Stops)
```text
BFS_FEWEST_STOPS(Graph, src, dst):
    if src == dst: return [src], 0.0
    queue <- empty FIFO queue
    visited <- {src}
    parent[src] <- NULL
    ENQUEUE(queue, src)

    while queue is not empty:
        u <- DEQUEUE(queue)
        if u == dst:
            path <- RECONSTRUCT_PATH(parent, dst)
            return path, SUM_EDGE_WEIGHTS(Graph, path)
        for each (v, weight) in Graph.adj[u]:
            if v not in visited:
                visited <- visited U {v}
                parent[v] <- u
                ENQUEUE(queue, v)

    return NO_ROUTE_FOUND
```

### Dijkstra (Shortest Distance)
```text
DIJKSTRA_SHORTEST_DISTANCE(Graph, src, dst):
    for each vertex v in Graph.stops:
        dist[v] <- INFINITY
        parent[v] <- NULL
    dist[src] <- 0.0
    settled <- empty set
    min_heap <- [(0.0, src)]

    while min_heap is not empty:
        (curr_dist, u) <- EXTRACT_MIN(min_heap)
        if u in settled: continue
        settled <- settled U {u}
        if u == dst:
            return RECONSTRUCT_PATH(parent, dst), dist[dst]

        for each (v, weight) in Graph.adj[u]:
            if v not in settled and curr_dist + weight < dist[v]:
                dist[v] <- curr_dist + weight
                parent[v] <- u
                INSERT(min_heap, (dist[v], v))

    return NO_ROUTE_FOUND
```

---

## 12. Flowcharts

### BFS Flowchart
```mermaid
flowchart TD
    A(["Start: src, dst"]) --> B{"src == dst?"}
    B -- Yes --> C["Return [src], 0 km"]
    B -- No --> D["Init Queue=[src], visited={src}, parent[src]=None"]
    D --> E{"Queue empty?"}
    E -- Yes --> F["Return Unreachable"]
    E -- No --> G["u = queue.popleft()"]
    G --> H{"u == dst?"}
    H -- Yes --> I["Reconstruct path & sum edge weights"]
    H -- No --> J["For unvisited neighbor v: mark visited, parent[v]=u, enqueue v"]
    J --> E
```

### Dijkstra Flowchart
```mermaid
flowchart TD
    A(["Start: src, dst"]) --> B["Init dist[src]=0, others=inf, heap=[(0, src)]"]
    B --> C{"Heap empty?"}
    C -- Yes --> D["Return Unreachable"]
    C -- No --> E["Pop (curr_dist, u) from min-heap"]
    E --> F{"u already settled?"}
    F -- Yes --> C
    F -- No --> G["Mark u settled"]
    G --> H{"u == dst?"}
    H -- Yes --> I["Reconstruct path & return dist[dst]"]
    H -- No --> J["Relax neighbors (v, w): if curr_dist + w < dist[v], update & push"]
    J --> C
```

---

## 13. Implementation

The project is implemented across modular Python and frontend files:
- `bus_data.py`: Sample dataset (`16` stops, `27` weighted bidirectional connections).
- `graph.py`: `BusGraph` Adjacency List with validation, search, and stats.
- `algorithms.py`: `bfs_shortest_stops()` and `dijkstra_shortest_distance()`.
- `benchmark.py`: `measure_algorithm()` and `run_comparison_benchmark()` using `time.perf_counter()`.
- `app.py`: Flask server exposing HTML and REST API endpoints.
- `templates/index.html`, `static/css/style.css`, `static/js/main.js`: Responsive UI with SVG Graph View, Leaflet Map View, and Chart.js charts.

---

## 14. Results and Screenshots

Running the sample dataset (`16` stops, `27` connections) clearly demonstrates the divergence between minimum stops and minimum distance:

| Test Scenario | BFS Route (Fewest Stops) | Dijkstra Route (Shortest Distance) | Outcome |
|---|---|---|---|
| `S01` &rarr; `S15` | `S01 -> S06 -> S15` (3 stops, `11.3 km`) | `S01 -> S02 -> S03 -> S05 -> S07 -> S15` (6 stops, `7.4 km`) | BFS saves 3 stops; Dijkstra saves `3.9 km` |
| `S01` &rarr; `S14` | `S01 -> S08 -> S14` (3 stops, `7.8 km`) | `S01 -> S08 -> S09 -> S14` (4 stops, `6.6 km`) | BFS saves 1 stop; Dijkstra saves `1.2 km` |
| `S04` &rarr; `S15` | `S04 -> S07 -> S15` (3 stops, `6.9 km`) | `S04 -> S05 -> S07 -> S15` (4 stops, `5.6 km`) | BFS saves 1 stop; Dijkstra saves `1.3 km` |
| `S01` &rarr; `S16` | Unreachable | Unreachable | Clean disconnected-stop handling |

*(For your college submission report, run `python app.py`, open `http://127.0.0.1:5000`, and capture screenshots of the Dashboard, Route Finder `S01 -> S15`, Comparison Table, Graph/Map Visualisation, Network Manager, and Performance Charts.)*

---

## 15. Performance Comparison

Execution time is measured dynamically on the user's machine over configurable trials (default `100` trials) using `time.perf_counter()`. On a 16-vertex graph, both algorithms complete in microseconds, with BFS generally executing slightly faster per run because it avoids $O(\log V)$ binary-heap insertions and priority comparisons. As $|V|$ and $|E|$ grow into thousands of stops, the gap between $O(V + E)$ and $O((V + E)\log V)$ becomes progressively clearer.

---

## 16. Time and Space Complexity

| Metric | BFS | Dijkstra (Binary Heap) |
|---|---|---|
| **Time Complexity** | $O(V + E)$ | $O((V + E) \log V)$ |
| **Space Complexity** | $O(V)$ | $O(V + E)$ |
| **Primary Overhead** | Queue + `visited` set | Min-heap operations + `distances` map |
| **Guaranteed Optimal For** | Unweighted / hop count | Non-negative edge weights |

---

## 17. Advantages and Limitations

### Advantages
- Clear separation of concerns between data, graph structure, algorithms, and UI.
- 100% manual DSA implementation without black-box graph libraries.
- Real runtime benchmarking rather than hardcoded numbers.
- Works offline via built-in SVG topology view even without internet access.

### Limitations
- Sample dataset is synthetic and does not include live traffic delays, bus schedules, or transfer penalties.
- In-memory graph resets when the Flask server restarts unless backed by a database.
- Dijkstra assumes non-negative edge weights (valid for road distances, not negative weights).

---

## 18. Future Enhancements

- Load real municipal transit feeds (GTFS / OpenStreetMap road networks).
- Add **A* Search** using Haversine geographic heuristic to compare informed vs uninformed search.
- Model **time-dependent schedules** and bus transfer wait penalties.
- Persist user-added bus stops and routes in SQLite or PostgreSQL.

---

## 19. Conclusion

The **City Bus Route Optimiser** successfully demonstrates how two core DSA II algorithms—BFS and Dijkstra—solve different real-world transit problems on the exact same Adjacency List graph. By combining from-scratch Python implementations, rigorous unit/API tests, live execution-time benchmarking, and visual route comparison, the project satisfies both academic DSA rigour and practical usability.

---

## 20. References

1. T. H. Cormen, C. E. Leiserson, R. L. Rivest, and C. Stein, *Introduction to Algorithms* (4th ed.), MIT Press.
2. R. Sedgewick and K. Wayne, *Algorithms* (4th ed.), Addison-Wesley.
3. Python Software Foundation, `collections.deque`, `heapq`, and `time.perf_counter` Documentation.
4. Pallets Projects, *Flask Web Framework Documentation*.
5. Chart.js & Leaflet.js Official Documentation.

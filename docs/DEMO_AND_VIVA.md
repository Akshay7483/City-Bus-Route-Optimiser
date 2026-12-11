# Demonstration Script, Source Code Walkthrough & Viva Q&A

---

## 1. Live Project Demonstration Script (5-Minute Viva Demo)

1. **Launch & Dashboard (45 sec):**
   - Run `python app.py` and open `http://127.0.0.1:5000`.
   - Point out the KPI cards (`16 Stops`, `27 Connections`, `Adjacency List`, `Sample City` disclaimer) and the BFS vs Dijkstra educational cards.
2. **Demonstrate Route Divergence (90 sec):**
   - In **Route Finder**, click the preset `S01 -> S15 (Diverges)`.
   - Show the **BFS card** (`S01 -> S06 -> S15`, 3 stops, `11.3 km`) vs the **Dijkstra card** (`S01 -> S02 -> S03 -> S05 -> S07 -> S15`, 6 stops, `7.4 km`).
   - Expand the **Step-by-step trace** inside both cards to show level-by-level traversal vs min-heap edge relaxation.
3. **Comparison & Dual Visualisation (60 sec):**
   - Scroll to the **Comparison Table** and explain the 6 rows (`objective`, `route`, `stops`, `distance`, `measured execution time`, `time complexity`).
   - Scroll to **Route Visualisation**, show the blue (BFS) and orange (Dijkstra) routes on the **Graph View (SVG)**, then toggle to **Map View (Leaflet)**.
4. **Edge Cases & Network Management (60 sec):**
   - Click `S01 -> S16 (Unreachable)` to demonstrate disconnected-stop handling.
   - Scroll to **Bus Network Management**, open the **Adjacency List** tab, add a new connection from `S15` to `S16` (`2.0 km`), and re-run `S01 -> S16` to prove the live graph updates immediately! Click **Reset to Sample Dataset** afterward.
5. **Performance Analysis & Automated Tests (45 sec):**
   - Show the **Chart.js** average time, stops vs distance, and 20-trial stability graphs.
   - Briefly show `pytest -v` passing all 14 tests in the terminal.

---

## 2. Complete Source Code Walkthrough (Beginner Summary)

- **`bus_data.py`:** Pure data module (`DATASET_INFO`, `SAMPLE_STOPS`, `SAMPLE_CONNECTIONS`). Keeps data independent from DSA code.
- **`graph.py`:** Defines `BusGraph` with `self.stops` (vertex metadata) and `self.adj` (adjacency list mapping `stop_id -> [(neighbor_id, distance)]`). Validates duplicate stops, negative weights, and self-loops.
- **`algorithms.py`:**
  - `bfs_shortest_stops()`: Uses `collections.deque` (FIFO queue), `visited` set, and `parent` dictionary. Stops as soon as destination is popped and sums edge weights afterward.
  - `dijkstra_shortest_distance()`: Uses `heapq` (binary min-heap), `distances` dictionary initialized to `inf`, `settled` set, and edge relaxation.
- **`benchmark.py`:** Calls `time.perf_counter()` around repeated executions (`trials=100` default) to compute real average, min, and max times in milliseconds and microseconds.
- **`app.py`:** Flask REST server providing `/` (HTML dashboard) plus `/api/network`, `/api/stops`, `/api/connections`, `/api/network/reset`, and `/api/route`.
- **`static/js/main.js`:** Fetches JSON from Flask, updates DOM tables/cards, draws the custom SVG graph and Leaflet map, and renders Chart.js charts.

---

## 3. Common BTech DSA II Viva Questions & Answers

**Q1. Why did you choose an Adjacency List instead of an Adjacency Matrix?**
> An Adjacency Matrix takes $O(V^2)$ space regardless of how many roads exist. A city bus network is sparse—each stop connects to only a few neighbors—so an Adjacency List uses $O(V + E)$ memory and lets BFS and Dijkstra iterate only over real neighbors.

**Q2. Can BFS ever find the shortest distance on a weighted graph?**
> Only by coincidence (when all edge weights are equal, or when the minimum-hop path happens to have the smallest total weight). In general, BFS ignores weights and only guarantees the minimum number of edges.

**Q3. Why does Dijkstra fail if there are negative edge weights?**
> Dijkstra greedily assumes that once a node is popped from the min-heap with the smallest cumulative distance, no future path can reduce its distance. A negative edge later in the graph could violate that assumption. (Road distances are always positive, so Dijkstra is guaranteed optimal here.)

**Q4. What is the time complexity of your Dijkstra implementation and why?**
> $O((V + E) \log V)$ using Python's binary min-heap (`heapq`). Extracting the minimum vertex takes $O(\log V)$ up to $V$ times, and each edge relaxation may push a new entry into the heap in $O(\log V)$ time.

**Q5. How do you reconstruct the actual bus route path after the algorithm finishes?**
> Both algorithms maintain a `parent` dictionary storing `parent[neighbor] = current` whenever a shorter/first path to `neighbor` is found. Once the destination is reached, `_reconstruct_path()` walks backward from destination to source via `parent` and reverses the list.

**Q6. Why do you run multiple trials in `benchmark.py` instead of timing just once?**
> A single run on a 16-node graph takes only a few microseconds, which can be skewed by OS background scheduling or CPU cache warm-up. Running 100+ trials with `time.perf_counter()` gives a stable average execution time.

**Q7. What happens in your app if a user selects a disconnected bus stop or the same start and end stop?**
> If `source == destination`, both algorithms return immediately with `[source]`, `1` stop, `0` edges, and `0.0 km`. If the destination is unreachable (like `S16` in the sample dataset), both return `found = False` and the UI displays a clear alert without crashing.

/* Static GitHub Pages fallback engine (used only when Flask API is unavailable). */

(function () {
  class StaticBusBackend {
    constructor() {
      this.stops = {};
      this.adj = {};
      this.edgeRoutes = {};
      this.datasetInfo = {};
      this.routes = [];
      this.loaded = false;
    }

    async ensureLoaded() {
      if (this.loaded) return;
      const res = await fetch("./data/bmtc_network.json");
      if (!res.ok) throw new Error("Unable to load ./data/bmtc_network.json");
      const raw = await res.json();
      this._loadRaw(raw);
      this.loaded = true;
    }

    _loadRaw(raw) {
      this.stops = {};
      this.adj = {};
      this.edgeRoutes = {};
      this.datasetInfo = raw.dataset_info || {};
      this.routes = raw.routes || [];
      this._rawCache = raw;

      (raw.stops || []).forEach((s) => {
        const id = s.id.toUpperCase();
        this.stops[id] = { ...s, id };
        this.adj[id] = [];
      });

      (raw.connections || []).forEach((c) => {
        this._addEdgeInternal(c.source, c.destination, c.distance, c.routes || []);
      });
    }

    _pairKey(a, b) {
      return a < b ? `${a}|${b}` : `${b}|${a}`;
    }

    _addEdgeInternal(srcId, dstId, distance, routes = []) {
      const src = srcId.trim().toUpperCase();
      const dst = dstId.trim().toUpperCase();
      if (!this.stops[src]) throw new Error(`Source stop '${src}' does not exist.`);
      if (!this.stops[dst]) throw new Error(`Destination stop '${dst}' does not exist.`);
      if (src === dst) throw new Error("Source and destination stops cannot be the same.");
      const w = Math.round(Number(distance) * 1000) / 1000;
      if (!(w > 0)) throw new Error("Distance must be greater than 0 km.");
      if (this.adj[src].some(([nid]) => nid === dst)) {
        throw new Error(`Connection between '${src}' and '${dst}' already exists.`);
      }
      this.adj[src].push([dst, w]);
      this.adj[dst].push([src, w]);
      this.edgeRoutes[this._pairKey(src, dst)] = [...new Set(routes)].sort();
    }

    _getStats() {
      return {
        total_stops: Object.keys(this.stops).length,
        total_connections: Object.keys(this.edgeRoutes).length,
        total_routes: this.routes.length,
      };
    }

    _getAllStops() {
      return Object.keys(this.stops)
        .sort()
        .map((id) => this.stops[id]);
    }

    _getAllEdges() {
      const seen = new Set();
      const edges = [];
      Object.keys(this.adj)
        .sort()
        .forEach((src) => {
          this.adj[src].forEach(([dst, weight]) => {
            const pair = this._pairKey(src, dst);
            if (seen.has(pair)) return;
            seen.add(pair);
            edges.push({
              source: src,
              source_name: this.stops[src].name,
              destination: dst,
              destination_name: this.stops[dst].name,
              distance: weight,
              routes: this.edgeRoutes[pair] || [],
            });
          });
        });
      return edges;
    }

    _toAdjacency() {
      const out = {};
      Object.keys(this.adj)
        .sort()
        .forEach((sid) => {
          out[sid] = this.adj[sid].map(([nbr, w]) => ({
            neighbor_id: nbr,
            neighbor_name: this.stops[nbr].name,
            distance: w,
          }));
        });
      return out;
    }

    _reconstruct(parent, endId) {
      const path = [];
      let cur = endId;
      while (cur !== null && cur !== undefined) {
        path.push(cur);
        cur = parent[cur];
      }
      path.reverse();
      return path;
    }

    _buildSegments(path) {
      const segs = [];
      for (let i = 0; i < path.length - 1; i++) {
        const u = path[i];
        const v = path[i + 1];
        const found = this.adj[u].find(([nid]) => nid === v);
        segs.push({
          from: u,
          from_name: this.stops[u].name,
          to: v,
          to_name: this.stops[v].name,
          distance: Math.round(found[1] * 1000) / 1000,
        });
      }
      return segs;
    }

    _bfs(src, dst) {
      if (src === dst) {
        return {
          algorithm: "BFS",
          objective: "Fewest stops",
          found: true,
          path: [src],
          stops: [this.stops[src]],
          segments: [],
          stop_count: 1,
          edge_count: 0,
          total_distance: 0.0,
          nodes_explored: 1,
          trace: [`Start and destination are the same stop (${src}: ${this.stops[src].name}).`],
          explanation: "BFS starts and stops immediately because source and destination are identical.",
        };
      }

      const queue = [src];
      let head = 0;
      const visited = new Set([src]);
      const parent = { [src]: null };
      const level = { [src]: 0 };
      const trace = [`Level 0: Enqueue start stop ${src} (${this.stops[src].name}).`];
      let nodesExplored = 0;
      let found = false;

      while (head < queue.length) {
        const cur = queue[head++];
        nodesExplored += 1;
        const curLvl = level[cur];
        if (cur === dst) {
          found = true;
          trace.push(`Level ${curLvl}: Popped destination ${dst} (${this.stops[dst].name}); route found.`);
          break;
        }
        const discovered = [];
        for (const [nbr] of this.adj[cur]) {
          if (!visited.has(nbr)) {
            visited.add(nbr);
            parent[nbr] = cur;
            level[nbr] = curLvl + 1;
            queue.push(nbr);
            discovered.push(nbr);
          }
        }
        if (discovered.length && trace.length < 12) {
          trace.push(`Level ${curLvl + 1} from ${cur}: discovered ${discovered.join(", ")}.`);
        }
      }

      if (!found) {
        return {
          algorithm: "BFS",
          objective: "Fewest stops",
          found: false,
          path: [],
          stops: [],
          segments: [],
          stop_count: 0,
          edge_count: 0,
          total_distance: null,
          nodes_explored: nodesExplored,
          trace: [...trace, `Queue exhausted without reaching ${dst}.`],
          message: `No bus route connects '${src}' to '${dst}'.`,
          explanation: "Destination lies in a disconnected component.",
        };
      }

      const path = this._reconstruct(parent, dst);
      const segments = this._buildSegments(path);
      const totalDist = Math.round(segments.reduce((a, b) => a + b.distance, 0) * 1000) / 1000;
      return {
        algorithm: "BFS",
        objective: "Fewest stops",
        found: true,
        path,
        stops: path.map((id) => this.stops[id]),
        segments,
        stop_count: path.length,
        edge_count: path.length - 1,
        total_distance: totalDist,
        nodes_explored: nodesExplored,
        trace,
        explanation: `BFS explored level by level using a FIFO queue, reaching ${dst} in ${path.length - 1} hop(s) (${path.length} stops) with a total distance of ${totalDist} km.`,
      };
    }

    _dijkstra(src, dst) {
      if (src === dst) {
        return {
          algorithm: "Dijkstra",
          objective: "Shortest distance",
          found: true,
          path: [src],
          stops: [this.stops[src]],
          segments: [],
          stop_count: 1,
          edge_count: 0,
          total_distance: 0.0,
          nodes_explored: 1,
          trace: [`Start and destination are the same stop (${src}: ${this.stops[src].name}).`],
          explanation: "Dijkstra starts and stops immediately because source and destination are identical.",
        };
      }

      const dist = {};
      Object.keys(this.stops).forEach((id) => (dist[id] = Infinity));
      dist[src] = 0;
      const parent = { [src]: null };
      const settled = new Set();
      const heap = [[0, src]];
      const trace = [`Initialize dist[${src}] = 0.0 km, all other stops = inf.`];
      let nodesExplored = 0;

      const push = (item) => {
        heap.push(item);
        let i = heap.length - 1;
        while (i > 0) {
          const p = (i - 1) >> 1;
          if (heap[p][0] <= heap[i][0]) break;
          [heap[p], heap[i]] = [heap[i], heap[p]];
          i = p;
        }
      };

      const pop = () => {
        const top = heap[0];
        const last = heap.pop();
        if (heap.length > 0) {
          heap[0] = last;
          let i = 0;
          while (true) {
            let l = 2 * i + 1;
            let r = 2 * i + 2;
            let s = i;
            if (l < heap.length && heap[l][0] < heap[s][0]) s = l;
            if (r < heap.length && heap[r][0] < heap[s][0]) s = r;
            if (s === i) break;
            [heap[i], heap[s]] = [heap[s], heap[i]];
            i = s;
          }
        }
        return top;
      };

      while (heap.length > 0) {
        const [curDist, cur] = pop();
        if (settled.has(cur) || curDist > dist[cur]) continue;
        settled.add(cur);
        nodesExplored += 1;

        if (cur === dst) {
          trace.push(`Popped minimum-distance destination ${dst} at ${Math.round(curDist * 1000) / 1000} km; shortest path finalized.`);
          break;
        }

        const relaxed = [];
        for (const [nbr, w] of this.adj[cur]) {
          if (settled.has(nbr)) continue;
          const cand = Math.round((curDist + w) * 1000000) / 1000000;
          if (cand < dist[nbr]) {
            dist[nbr] = cand;
            parent[nbr] = cur;
            push([cand, nbr]);
            relaxed.push(`${nbr}=${Math.round(cand * 1000) / 1000}km`);
          }
        }
        if (relaxed.length && trace.length < 12) {
          trace.push(`Settled ${cur} (${Math.round(curDist * 1000) / 1000} km) -> relaxed ${relaxed.join(", ")}.`);
        }
      }

      if (!Number.isFinite(dist[dst])) {
        return {
          algorithm: "Dijkstra",
          objective: "Shortest distance",
          found: false,
          path: [],
          stops: [],
          segments: [],
          stop_count: 0,
          edge_count: 0,
          total_distance: null,
          nodes_explored: nodesExplored,
          trace: [...trace, `Min-heap exhausted; ${dst} remains unreachable.`],
          message: `No bus route connects '${src}' to '${dst}'.`,
          explanation: "Destination is unreachable.",
        };
      }

      const path = this._reconstruct(parent, dst);
      const segments = this._buildSegments(path);
      const totalDist = Math.round(dist[dst] * 1000) / 1000;
      return {
        algorithm: "Dijkstra",
        objective: "Shortest distance",
        found: true,
        path,
        stops: path.map((id) => this.stops[id]),
        segments,
        stop_count: path.length,
        edge_count: path.length - 1,
        total_distance: totalDist,
        nodes_explored: nodesExplored,
        trace,
        explanation: `Dijkstra settled minimum-distance stops via binary min-heap, finding a ${totalDist} km route through ${path.length} stops (${path.length - 1} hops).`,
      };
    }

    _measure(fn, src, dst, trials) {
      const timesMs = [];
      let lastRes = null;
      for (let i = 0; i < trials; i++) {
        const t0 = performance.now();
        lastRes = fn(src, dst);
        const t1 = performance.now();
        timesMs.push(t1 - t0);
      }
      const total = timesMs.reduce((a, b) => a + b, 0);
      const avg = total / trials;
      return {
        result: lastRes,
        timing: {
          avg_time_ms: Number(avg.toFixed(6)),
          avg_time_us: Number((avg * 1000).toFixed(3)),
          min_time_ms: Number(Math.min(...timesMs).toFixed(6)),
          max_time_ms: Number(Math.max(...timesMs).toFixed(6)),
          total_time_ms: Number(total.toFixed(6)),
          sample_trial_us: timesMs.slice(0, 20).map((t) => Number((t * 1000).toFixed(3))),
        },
      };
    }

    async handle(url, options = {}) {
      await this.ensureLoaded();
      const method = (options.method || "GET").toUpperCase();
      const body = options.body ? JSON.parse(options.body) : {};

      if (url === "/api/network" && method === "GET") {
        return {
          ok: true,
          status: 200,
          data: {
            dataset_info: this.datasetInfo,
            stats: this._getStats(),
            stops: this._getAllStops(),
            edges: this._getAllEdges(),
            adjacency: this._toAdjacency(),
          },
        };
      }

      if (url.startsWith("/api/stops") && method === "GET") {
        const q = decodeURIComponent((url.split("q=")[1] || "")).trim().toLowerCase();
        const stops = !q
          ? this._getAllStops()
          : this._getAllStops().filter(
              (s) =>
                s.id.toLowerCase().includes(q) ||
                s.name.toLowerCase().includes(q) ||
                s.zone.toLowerCase().includes(q)
            );
        return { ok: true, status: 200, data: { stops } };
      }

      if (url === "/api/stops" && method === "POST") {
        try {
          const cid = String(body.id || "").trim().toUpperCase();
          const cname = String(body.name || "").trim();
          if (!cid) throw new Error("Bus stop ID cannot be empty.");
          if (!cname) throw new Error("Bus stop name cannot be empty.");
          if (this.stops[cid]) throw new Error(`Bus stop '${cid}' already exists.`);
          const stop = {
            id: cid,
            name: cname,
            lat: Number(body.lat ?? 12.9716),
            lng: Number(body.lng ?? 77.5946),
            zone: String(body.zone || "Custom").trim() || "Custom",
          };
          this.stops[cid] = stop;
          this.adj[cid] = [];
          return {
            ok: true,
            status: 201,
            data: { message: `Added bus stop '${cid} - ${cname}'.`, stop, stats: this._getStats() },
          };
        } catch (err) {
          return { ok: false, status: 400, data: { error: err.message } };
        }
      }

      if (url === "/api/connections" && method === "POST") {
        try {
          this._addEdgeInternal(body.source, body.destination, body.distance, []);
          const s = body.source.trim().toUpperCase();
          const d = body.destination.trim().toUpperCase();
          const w = Math.round(Number(body.distance) * 1000) / 1000;
          return {
            ok: true,
            status: 201,
            data: { message: `Added connection ${s} <-> ${d} (${w} km).`, stats: this._getStats() },
          };
        } catch (err) {
          return { ok: false, status: 400, data: { error: err.message } };
        }
      }

      if (url === "/api/network/reset" && method === "POST") {
        this._loadRaw(this._rawCache);
        return {
          ok: true,
          status: 200,
          data: { message: "Network reset to the Bengaluru BMTC dataset.", stats: this._getStats() },
        };
      }

      if (url === "/api/route" && method === "POST") {
        const src = String(body.source || "").trim().toUpperCase();
        const dst = String(body.destination || "").trim().toUpperCase();
        const trials = Math.max(1, Math.min(2000, Number(body.trials || 100)));
        if (!this.stops[src]) return { ok: false, status: 400, data: { error: `Invalid starting bus stop: '${src}'.` } };
        if (!this.stops[dst]) return { ok: false, status: 400, data: { error: `Invalid destination bus stop: '${dst}'.` } };

        const bfsM = this._measure((a, b) => this._bfs(a, b), src, dst, trials);
        const dijkM = this._measure((a, b) => this._dijkstra(a, b), src, dst, trials);
        const bfs = { ...bfsM.result, timing: bfsM.timing };
        const dijk = { ...dijkM.result, timing: dijkM.timing };

        const diffText =
          !bfs.found || !dijk.found
            ? "Both algorithms agree no route exists because the destination is disconnected."
            : JSON.stringify(bfs.path) === JSON.stringify(dijk.path)
            ? "For this pair of stops, fewest stops and shortest total distance produce the exact same route."
            : `BFS chose ${dijk.stop_count - bfs.stop_count} fewer stop(s) (${bfs.stop_count} vs ${dijk.stop_count}), costing ${Math.round((bfs.total_distance - dijk.total_distance) * 1000) / 1000} km extra (${bfs.total_distance} km vs ${dijk.total_distance} km).`;

        return {
          ok: true,
          status: 200,
          data: {
            source: this.stops[src],
            destination: this.stops[dst],
            trials,
            graph_stats: this._getStats(),
            bfs,
            dijkstra: dijk,
            comparison_table: [
              { parameter: "Algorithm objective", bfs: "Fewest stops", dijkstra: "Shortest distance" },
              { parameter: "Route", bfs: bfs.found ? bfs.path.join(" -> ") : "No route found", dijkstra: dijk.found ? dijk.path.join(" -> ") : "No route found" },
              { parameter: "Number of stops", bfs: bfs.found ? bfs.stop_count : "N/A", dijkstra: dijk.found ? dijk.stop_count : "N/A" },
              { parameter: "Total distance", bfs: bfs.found ? `${bfs.total_distance} km` : "N/A", dijkstra: dijk.found ? `${dijk.total_distance} km` : "N/A" },
              { parameter: "Execution time", bfs: `${bfs.timing.avg_time_ms.toFixed(4)} ms (${bfs.timing.avg_time_us.toFixed(2)} us avg over ${trials} trials)`, dijkstra: `${dijk.timing.avg_time_ms.toFixed(4)} ms (${dijk.timing.avg_time_us.toFixed(2)} us avg over ${trials} trials)` },
              { parameter: "Time complexity", bfs: "O(V + E)", dijkstra: "O((V + E) log V) with a binary heap" },
            ],
            analysis: {
              routes_differ: JSON.stringify(bfs.path) !== JSON.stringify(dijk.path),
              speed_ratio: bfs.timing.avg_time_us > 0 ? Number((dijk.timing.avg_time_us / bfs.timing.avg_time_us).toFixed(2)) : 1,
              difference_explanation: diffText,
            },
          },
        };
      }

      return { ok: false, status: 404, data: { error: "Endpoint not found." } };
    }
  }

  window.StaticBusBackend = new StaticBusBackend();
})();

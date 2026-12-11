/* City Bus Route Optimiser - Upgraded UI/UX Controller & Visualisation */

const state = {
  stops: [],
  edges: [],
  edgeLookup: {},
  adjacency: {},
  lastReport: null,
  zoomMode: "route", // "route" | "city"
  charts: {
    time: null,
    metrics: null,
    trials: null,
  },
  map: null,
  mapLayers: null,
};

const el = (id) => document.getElementById(id);

async function apiFetch(url, options = {}) {
  const isStaticHost = window.location.hostname.endsWith("github.io");
  if (!isStaticHost) {
    try {
      const res = await fetch(url, options);
      const contentType = res.headers.get("content-type") || "";
      if (contentType.includes("application/json")) {
        const data = await res.json();
        return { ok: res.ok, status: res.status, data };
      }
    } catch (_) {
      // Fall through to static backend when running without Flask server
    }
  }
  if (window.StaticBusBackend) {
    return window.StaticBusBackend.handle(url, options);
  }
  throw new Error("Backend unavailable");
}

function showToast(message, isError = false) {
  const container = el("toast-container");
  const toast = document.createElement("div");
  toast.className = `toast${isError ? " toast-error" : ""}`;
  toast.textContent = message;
  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3400);
}

function showAlert(targetId, message, type = "error") {
  const box = el(targetId);
  box.textContent = message;
  box.className = `alert alert-${type}`;
}

function hideAlert(targetId) {
  el(targetId).className = "alert hidden";
}

function edgeKey(a, b) {
  return a < b ? `${a}|${b}` : `${b}|${a}`;
}

function updateStatsUI(stats) {
  el("kpi-stops").textContent = stats.total_stops;
  el("kpi-edges").textContent = stats.total_connections;
  el("nav-stats-pill").textContent = `${stats.total_stops} Stops \u2022 ${stats.total_connections} Edges`;
}

/* Searchable Combobox for 390+ Bengaluru BMTC Stops */
function setComboboxSelection(selectId, stopId) {
  const select = el(selectId);
  const searchInput = el(`${selectId}-search`);
  const stop = state.stops.find((s) => s.id === stopId);
  if (!stop) return;
  select.value = stop.id;
  searchInput.value = `${stop.name} (${stop.id})`;
}

function renderComboboxMenu(selectId, query = "") {
  const menu = el(`${selectId}-menu`);
  const currentVal = el(selectId).value;
  const term = query.trim().toLowerCase();

  const sorted = [...state.stops].sort((a, b) => a.name.localeCompare(b.name));
  const matches = term
    ? sorted.filter(
        (s) =>
          s.name.toLowerCase().includes(term) ||
          s.id.toLowerCase().includes(term) ||
          s.zone.toLowerCase().includes(term)
      )
    : sorted;

  menu.innerHTML = "";
  if (matches.length === 0) {
    menu.innerHTML = `<div class="combo-empty">No matching BMTC stops found</div>`;
    return;
  }

  matches.slice(0, 60).forEach((stop) => {
    const item = document.createElement("button");
    item.type = "button";
    item.className = `combo-item${stop.id === currentVal ? " selected" : ""}`;
    item.setAttribute("role", "option");
    item.innerHTML = `
      <span>${stop.name}</span>
      <span class="combo-meta">${stop.id} \u2022 ${stop.zone}</span>
    `;
    item.addEventListener("mousedown", (e) => {
      e.preventDefault();
      setComboboxSelection(selectId, stop.id);
      menu.classList.add("hidden");
    });
    menu.appendChild(item);
  });
}

function initCombobox(selectId) {
  const searchInput = el(`${selectId}-search`);
  const menu = el(`${selectId}-menu`);
  const wrapper = searchInput.closest(".combobox");
  const clearBtn = wrapper.querySelector(".combo-clear");

  searchInput.addEventListener("focus", () => {
    searchInput.select();
    renderComboboxMenu(selectId, "");
    menu.classList.remove("hidden");
  });

  searchInput.addEventListener("input", () => {
    renderComboboxMenu(selectId, searchInput.value);
    menu.classList.remove("hidden");
  });

  searchInput.addEventListener("blur", () => {
    setTimeout(() => {
      menu.classList.add("hidden");
      const activeStop = state.stops.find((s) => s.id === el(selectId).value);
      if (activeStop) searchInput.value = `${activeStop.name} (${activeStop.id})`;
    }, 150);
  });

  clearBtn.addEventListener("click", () => {
    searchInput.value = "";
    searchInput.focus();
  });
}

function populateStopDropdowns(stops) {
  const selectors = ["start-stop", "end-stop", "edge-source", "edge-dest"];
  const previous = Object.fromEntries(selectors.map((id) => [id, el(id).value]));
  const sortedStops = [...stops].sort((a, b) => a.name.localeCompare(b.name));

  selectors.forEach((id) => {
    const select = el(id);
    select.innerHTML = "";
    sortedStops.forEach((stop) => {
      const option = document.createElement("option");
      option.value = stop.id;
      option.textContent = `${stop.name} (${stop.id})`;
      select.appendChild(option);
    });

    if (previous[id] && sortedStops.some((s) => s.id === previous[id])) {
      select.value = previous[id];
    }
  });

  if (!previous["start-stop"] && sortedStops.length > 0) {
    setComboboxSelection(
      "start-stop",
      sortedStops.some((s) => s.id === "ZL5YEBLN") ? "ZL5YEBLN" : sortedStops[0].id
    );
  } else if (el("start-stop").value) {
    setComboboxSelection("start-stop", el("start-stop").value);
  }

  if (!previous["end-stop"] && sortedStops.length > 1) {
    setComboboxSelection(
      "end-stop",
      sortedStops.some((s) => s.id === "F8AD3SAA")
        ? "F8AD3SAA"
        : sortedStops[sortedStops.length - 1].id
    );
  } else if (el("end-stop").value) {
    setComboboxSelection("end-stop", el("end-stop").value);
  }

  if (!previous["edge-dest"] && sortedStops.length > 1) el("edge-dest").value = sortedStops[1].id;
}

function renderStopsTable(stops) {
  const tbody = el("stops-tbody");
  tbody.innerHTML = "";
  if (stops.length === 0) {
    tbody.innerHTML = `<tr><td colspan="4" class="muted-text">No matching bus stops found.</td></tr>`;
    return;
  }
  stops.forEach((stop) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><code>${stop.id}</code></td>
      <td>${stop.name}</td>
      <td>${stop.zone}</td>
      <td><code>${stop.lat.toFixed(4)}, ${stop.lng.toFixed(4)}</code></td>
    `;
    tbody.appendChild(tr);
  });
}

function renderEdgesTable(edges) {
  const tbody = el("edges-tbody");
  tbody.innerHTML = "";
  if (edges.length === 0) {
    tbody.innerHTML = `<tr><td colspan="3" class="muted-text">No matching connections found.</td></tr>`;
    return;
  }
  edges.forEach((edge) => {
    const routeTag =
      edge.routes && edge.routes.length
        ? ` <span class="route-badge">${edge.routes.join(", ")}</span>`
        : "";
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><code>${edge.source}</code> ${edge.source_name}</td>
      <td><code>${edge.destination}</code> ${edge.destination_name}</td>
      <td><strong>${edge.distance} km</strong>${routeTag}</td>
    `;
    tbody.appendChild(tr);
  });
}

function renderAdjacencyView(adjacency) {
  const container = el("adjacency-list-view");
  container.innerHTML = "";
  const stopNames = Object.fromEntries(state.stops.map((s) => [s.id, s.name]));
  Object.entries(adjacency).forEach(([stopId, neighbors]) => {
    const card = document.createElement("div");
    card.className = "adj-card";
    const chips = neighbors.length
      ? neighbors
          .map((n) => `<span class="adj-tag" title="${n.neighbor_name}">${n.neighbor_id} (${n.distance} km)</span>`)
          .join("")
      : `<span class="muted-text">No connections</span>`;
    card.innerHTML = `<strong>${stopNames[stopId] || stopId} <code>${stopId}</code></strong><div class="adj-neighbors">${chips}</div>`;
    container.appendChild(card);
  });
}

async function loadNetwork() {
  const { data } = await apiFetch("/api/network");
  state.stops = data.stops;
  state.edges = data.edges;
  state.edgeLookup = Object.fromEntries(
    data.edges.map((e) => [edgeKey(e.source, e.destination), e])
  );
  state.adjacency = data.adjacency;

  updateStatsUI(data.stats);
  populateStopDropdowns(data.stops);
  renderStopsTable(data.stops);
  renderEdgesTable(data.edges);
  renderAdjacencyView(data.adjacency);
  drawSvgGraph();
  drawLeafletMap();
}

/* Vertical Transit Timeline for Long City Routes */
function renderPathTimeline(containerId, algoResult) {
  const container = el(containerId);
  container.innerHTML = "";

  if (!algoResult.found) {
    container.innerHTML = `<span class="muted-text">${algoResult.message || "Destination unreachable."}</span>`;
    return;
  }

  algoResult.stops.forEach((stop, idx) => {
    const isStart = idx === 0;
    const isEnd = idx === algoResult.stops.length - 1;
    const seg = idx < algoResult.segments.length ? algoResult.segments[idx] : null;
    const edgeMeta = seg ? state.edgeLookup[edgeKey(seg.from, seg.to)] : null;
    const routeBadges =
      edgeMeta && edgeMeta.routes && edgeMeta.routes.length
        ? edgeMeta.routes
            .slice(0, 3)
            .map((r) => `<span class="route-badge">${r}</span>`)
            .join(" ")
        : "";

    const row = document.createElement("div");
    row.className = "timeline-step";
    row.innerHTML = `
      <div class="timeline-rail">
        <span class="timeline-dot ${isStart ? "start" : isEnd ? "end" : ""}"></span>
        ${!isEnd ? `<span class="timeline-line"></span>` : ""}
      </div>
      <div class="timeline-body">
        <div class="timeline-stop-name">${idx + 1}. ${stop.name} <code>${stop.id}</code></div>
        ${
          seg
            ? `<div class="timeline-hop">&darr; ${seg.distance} km to next stop ${routeBadges}</div>`
            : `<div class="timeline-hop">Arrived at destination</div>`
        }
      </div>
    `;
    container.appendChild(row);
  });
}

function renderTraceList(listId, steps) {
  const ul = el(listId);
  ul.innerHTML = "";
  steps.forEach((step) => {
    const li = document.createElement("li");
    li.textContent = step;
    ul.appendChild(li);
  });
}

function renderRouteReport(report) {
  state.lastReport = report;
  const { bfs, dijkstra, comparison_table, analysis, trials } = report;

  el("route-results").classList.remove("hidden");

  // BFS card
  el("bfs-summary-title").textContent = bfs.found
    ? `${bfs.stops[0].name} \u2192 ${bfs.stops[bfs.stops.length - 1].name}`
    : "Destination Unreachable";
  el("bfs-stops-badge").textContent = bfs.found
    ? `${bfs.stop_count} Stops (${bfs.edge_count} hops)`
    : "Unreachable";
  el("bfs-dist-badge").textContent = bfs.found ? `${bfs.total_distance} km` : "N/A";
  el("bfs-time-badge").textContent = `${bfs.timing.avg_time_us.toFixed(1)} \u00b5s`;
  el("bfs-explanation").textContent = bfs.explanation;
  renderPathTimeline("bfs-path-chips", bfs);
  renderTraceList("bfs-trace-list", bfs.trace || []);

  // Dijkstra card
  el("dijk-summary-title").textContent = dijkstra.found
    ? `${dijkstra.stops[0].name} \u2192 ${dijkstra.stops[dijkstra.stops.length - 1].name}`
    : "Destination Unreachable";
  el("dijk-stops-badge").textContent = dijkstra.found
    ? `${dijkstra.stop_count} Stops (${dijkstra.edge_count} hops)`
    : "Unreachable";
  el("dijk-dist-badge").textContent = dijkstra.found ? `${dijkstra.total_distance} km` : "N/A";
  el("dijk-time-badge").textContent = `${dijkstra.timing.avg_time_us.toFixed(1)} \u00b5s`;
  el("dijk-explanation").textContent = dijkstra.explanation;
  renderPathTimeline("dijk-path-chips", dijkstra);
  renderTraceList("dijk-trace-list", dijkstra.trace || []);

  if (!bfs.found || !dijkstra.found) {
    showAlert("route-alert", "No connected bus route exists between the selected stops.", "error");
  } else {
    hideAlert("route-alert");
  }

  // Comparison Table
  const tbody = el("comparison-tbody");
  tbody.innerHTML = "";
  comparison_table.forEach((row) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${row.parameter}</td>
      <td>${row.bfs}</td>
      <td>${row.dijkstra}</td>
    `;
    tbody.appendChild(tr);
  });

  const callout = el("difference-callout");
  callout.textContent = analysis.difference_explanation;
  callout.classList.remove("hidden");

  // Performance KPIs
  el("perf-bfs-us").textContent = `${bfs.timing.avg_time_us.toFixed(2)} \u00b5s`;
  el("perf-bfs-ms").textContent = `${bfs.timing.avg_time_ms.toFixed(5)} ms avg`;
  el("perf-dijk-us").textContent = `${dijkstra.timing.avg_time_us.toFixed(2)} \u00b5s`;
  el("perf-dijk-ms").textContent = `${dijkstra.timing.avg_time_ms.toFixed(5)} ms avg`;
  el("perf-trials").textContent = trials;
  el("perf-ratio").textContent = `${analysis.speed_ratio}x`;
  el("perf-diff-explanation").textContent = analysis.difference_explanation;

  drawSvgGraph();
  drawLeafletMap();
  renderCharts(report);
}

function pathEdgeSet(path) {
  const set = new Set();
  for (let i = 0; i < path.length - 1; i++) {
    set.add(edgeKey(path[i], path[i + 1]));
  }
  return set;
}

function projectStops(stops, focusStops, width, height, pad = 62) {
  if (!stops.length) return {};
  const boundsSource = focusStops && focusStops.length >= 2 ? focusStops : stops;
  let minLat = Math.min(...boundsSource.map((s) => s.lat));
  let maxLat = Math.max(...boundsSource.map((s) => s.lat));
  let minLng = Math.min(...boundsSource.map((s) => s.lng));
  let maxLng = Math.max(...boundsSource.map((s) => s.lng));

  const latPad = Math.max((maxLat - minLat) * 0.22, 0.008);
  const lngPad = Math.max((maxLng - minLng) * 0.22, 0.008);
  minLat -= latPad;
  maxLat += latPad;
  minLng -= lngPad;
  maxLng += lngPad;

  const latSpan = maxLat - minLat || 0.01;
  const lngSpan = maxLng - minLng || 0.01;

  const coords = {};
  stops.forEach((s) => {
    const x = pad + ((s.lng - minLng) / lngSpan) * (width - pad * 2);
    const y = height - pad - ((s.lat - minLat) / latSpan) * (height - pad * 2);
    coords[s.id] = { x, y };
  });
  return coords;
}

function createSvgEl(tag, attrs = {}) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attrs).forEach(([k, v]) => node.setAttribute(k, String(v)));
  return node;
}

function drawSvgGraph() {
  const svg = el("network-svg");
  const tooltip = el("svg-tooltip");
  svg.innerHTML = "";
  const width = 960;
  const height = 560;

  const bfsStops = state.lastReport?.bfs?.found ? state.lastReport.bfs.stops : [];
  const dijkStops = state.lastReport?.dijkstra?.found ? state.lastReport.dijkstra.stops : [];
  const focusStops =
    state.zoomMode === "route" && (bfsStops.length || dijkStops.length)
      ? [...bfsStops, ...dijkStops]
      : state.stops;

  const coords = projectStops(state.stops, focusStops, width, height);

  const bfsPath = bfsStops.map((s) => s.id);
  const dijkPath = dijkStops.map((s) => s.id);
  const bfsEdges = pathEdgeSet(bfsPath);
  const dijkEdges = pathEdgeSet(dijkPath);

  const startId = state.lastReport?.source?.id;
  const endId = state.lastReport?.destination?.id;
  const denseGraph = state.stops.length > 40;

  state.edges.forEach((edge) => {
    const p1 = coords[edge.source];
    const p2 = coords[edge.destination];
    if (!p1 || !p2) return;

    const key = edgeKey(edge.source, edge.destination);
    const inBfs = bfsEdges.has(key);
    const inDijk = dijkEdges.has(key);

    svg.appendChild(
      createSvgEl("line", {
        x1: p1.x,
        y1: p1.y,
        x2: p2.x,
        y2: p2.y,
        stroke: inBfs || inDijk ? "rgba(147, 197, 253, 0.42)" : "rgba(59, 130, 246, 0.22)",
        "stroke-width": inBfs || inDijk ? 2 : denseGraph ? 1.1 : 1.8,
        "stroke-opacity": denseGraph && !inBfs && !inDijk ? 0.6 : 1,
      })
    );

    const dx = p2.x - p1.x;
    const dy = p2.y - p1.y;
    const len = Math.hypot(dx, dy) || 1;
    const nx = (-dy / len) * 4;
    const ny = (dx / len) * 4;

    if (inBfs) {
      svg.appendChild(
        createSvgEl("line", {
          x1: p1.x + (inDijk ? nx : 0),
          y1: p1.y + (inDijk ? ny : 0),
          x2: p2.x + (inDijk ? nx : 0),
          y2: p2.y + (inDijk ? ny : 0),
          stroke: "#38bdf8",
          "stroke-width": 4.4,
          "stroke-linecap": "round",
        })
      );
    }

    if (inDijk) {
      svg.appendChild(
        createSvgEl("line", {
          x1: p1.x - (inBfs ? nx : 0),
          y1: p1.y - (inBfs ? ny : 0),
          x2: p2.x - (inBfs ? nx : 0),
          y2: p2.y - (inBfs ? ny : 0),
          stroke: "#ffffff",
          "stroke-width": 4.0,
          "stroke-dasharray": "8 5",
          "stroke-linecap": "round",
        })
      );
    }

    if (!denseGraph || (state.zoomMode === "route" && (inBfs || inDijk))) {
      const mx = (p1.x + p2.x) / 2;
      const my = (p1.y + p2.y) / 2;
      const lbl = createSvgEl("text", {
        x: mx,
        y: my - 4,
        "text-anchor": "middle",
        fill: inBfs || inDijk ? "#e0f2fe" : "#93c5fd",
        "font-size": denseGraph ? "9" : "10.5",
        "font-weight": inBfs || inDijk ? "700" : "500",
      });
      lbl.textContent = `${edge.distance}km`;
      svg.appendChild(lbl);
    }
  });

  state.stops.forEach((stop) => {
    const pos = coords[stop.id];
    if (!pos) return;

    const onRoute = bfsPath.includes(stop.id) || dijkPath.includes(stop.id);
    let fill = "rgba(3, 8, 22, 0.9)";
    let stroke = "#3b82f6";
    let r = denseGraph ? 4 : 14;

    if (stop.id === startId) {
      fill = "#3b82f6";
      stroke = "#ffffff";
      r = 11;
    } else if (stop.id === endId) {
      fill = "#ffffff";
      stroke = "#1d4ed8";
      r = 11;
    } else if (bfsPath.includes(stop.id) && dijkPath.includes(stop.id)) {
      fill = "#1e3a8a";
      stroke = "#38bdf8";
      r = 6.5;
    } else if (bfsPath.includes(stop.id)) {
      fill = "#0c4a6e";
      stroke = "#38bdf8";
      r = 6;
    } else if (dijkPath.includes(stop.id)) {
      fill = "#1e293b";
      stroke = "#ffffff";
      r = 6;
    }

    const circle = createSvgEl("circle", {
      cx: pos.x,
      cy: pos.y,
      r,
      fill,
      stroke,
      "stroke-width": denseGraph && !onRoute ? 1.3 : 2.8,
      style: "cursor:pointer",
    });

    circle.addEventListener("mouseenter", () => {
      const rect = svg.getBoundingClientRect();
      tooltip.innerHTML = `<strong>${stop.name}</strong><br/>ID: ${stop.id} &bull; ${stop.zone}`;
      tooltip.style.left = `${Math.min(Math.max((pos.x / width) * rect.width + 10, 8), rect.width - 210)}px`;
      tooltip.style.top = `${Math.max((pos.y / height) * rect.height - 46, 8)}px`;
      tooltip.classList.remove("hidden");
    });
    circle.addEventListener("mouseleave", () => tooltip.classList.add("hidden"));
    svg.appendChild(circle);

    if (!denseGraph || stop.id === startId || stop.id === endId) {
      const nameText = createSvgEl("text", {
        x: pos.x,
        y: pos.y + r + 14,
        "text-anchor": "middle",
        fill: "#f8fafc",
        "font-size": "11",
        "font-weight": "700",
      });
      nameText.textContent = stop.name.length > 26 ? `${stop.name.slice(0, 25)}\u2026` : stop.name;
      svg.appendChild(nameText);
    }
  });
}

function drawLeafletMap() {
  if (typeof L === "undefined") {
    el("map-fallback-note").classList.remove("hidden");
    return;
  }

  if (!state.map) {
    state.map = L.map("leaflet-map").setView([12.9716, 77.5946], 12);
    const tileLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "&copy; OpenStreetMap contributors",
    });
    tileLayer.on("tileerror", () => el("map-fallback-note").classList.remove("hidden"));
    tileLayer.addTo(state.map);
    state.mapLayers = L.layerGroup().addTo(state.map);
  }

  state.mapLayers.clearLayers();
  const byId = Object.fromEntries(state.stops.map((s) => [s.id, s]));

  state.edges.forEach((edge) => {
    const s = byId[edge.source];
    const d = byId[edge.destination];
    if (!s || !d) return;
    const routesTxt =
      edge.routes && edge.routes.length ? `<br/>BMTC Routes: ${edge.routes.join(", ")}` : "";
    L.polyline(
      [
        [s.lat, s.lng],
        [d.lat, d.lng],
      ],
      { color: "#94a3b8", weight: 2, opacity: 0.45 }
    )
      .bindPopup(`${s.name} \u2194 ${d.name}: ${edge.distance} km${routesTxt}`)
      .addTo(state.mapLayers);
  });

  if (state.lastReport?.bfs?.found) {
    const pts = state.lastReport.bfs.stops.map((s) => [s.lat, s.lng]);
    L.polyline(pts, { color: "#38bdf8", weight: 6, opacity: 0.92 })
      .bindPopup(
        `BFS Route (${state.lastReport.bfs.stop_count} stops, ${state.lastReport.bfs.total_distance} km)`
      )
      .addTo(state.mapLayers);
  }

  if (state.lastReport?.dijkstra?.found) {
    const pts = state.lastReport.dijkstra.stops.map((s) => [s.lat + 0.00025, s.lng + 0.00025]);
    L.polyline(pts, { color: "#ffffff", weight: 4.5, dashArray: "8, 6", opacity: 0.95 })
      .bindPopup(
        `Dijkstra Route (${state.lastReport.dijkstra.stop_count} stops, ${state.lastReport.dijkstra.total_distance} km)`
      )
      .addTo(state.mapLayers);
  }

  const startId = state.lastReport?.source?.id;
  const endId = state.lastReport?.destination?.id;
  const bfsSet = new Set(state.lastReport?.bfs?.path || []);
  const dijkSet = new Set(state.lastReport?.dijkstra?.path || []);
  const denseGraph = state.stops.length > 40;

  state.stops.forEach((s) => {
    let color = "#1d4ed8";
    let borderColor = "#93c5fd";
    let radius = denseGraph ? 3.8 : 6;
    if (s.id === startId) {
      color = "#3b82f6";
      borderColor = "#ffffff";
      radius = 9;
    } else if (s.id === endId) {
      color = "#ffffff";
      borderColor = "#1d4ed8";
      radius = 9;
    } else if (bfsSet.has(s.id) || dijkSet.has(s.id)) {
      color = bfsSet.has(s.id) ? "#38bdf8" : "#93c5fd";
      borderColor = "#ffffff";
      radius = 6;
    }

    L.circleMarker([s.lat, s.lng], {
      radius,
      color: borderColor,
      weight: denseGraph && radius < 5 ? 1 : 2.5,
      fillColor: color,
      fillOpacity: denseGraph && radius < 5 ? 0.55 : 1,
    })
      .bindPopup(`<strong>${s.name}</strong><br/>ID: ${s.id} &bull; Zone: ${s.zone}`)
      .addTo(state.mapLayers);
  });

  if (state.zoomMode === "city") {
    state.map.setView([12.9716, 77.5946], 11);
  } else if (state.lastReport?.bfs?.found || state.lastReport?.dijkstra?.found) {
    const routeCoords = [
      ...(state.lastReport.bfs?.stops || []),
      ...(state.lastReport.dijkstra?.stops || []),
    ].map((s) => [s.lat, s.lng]);
    if (routeCoords.length > 1) {
      state.map.fitBounds(L.latLngBounds(routeCoords), { padding: [36, 36] });
    }
  }
}

function renderCharts(report) {
  if (typeof Chart === "undefined") return;
  const { bfs, dijkstra } = report;
  const gridColor = "rgba(59, 130, 246, 0.14)";
  const tickColor = "#cbd5e1";

  if (state.charts.time) state.charts.time.destroy();
  state.charts.time = new Chart(el("time-chart"), {
    type: "bar",
    data: {
      labels: ["BFS (Fewest Stops)", "Dijkstra (Shortest Distance)"],
      datasets: [
        {
          label: "Average Execution Time (\u00b5s)",
          data: [bfs.timing.avg_time_us, dijkstra.timing.avg_time_us],
          backgroundColor: ["rgba(56, 189, 248, 0.85)", "rgba(37, 99, 235, 0.85)"],
          borderColor: ["#38bdf8", "#93c5fd"],
          borderWidth: 1,
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: tickColor }, grid: { color: gridColor } },
        y: { beginAtZero: true, ticks: { color: tickColor }, grid: { color: gridColor } },
      },
    },
  });

  if (state.charts.metrics) state.charts.metrics.destroy();
  state.charts.metrics = new Chart(el("route-metrics-chart"), {
    type: "bar",
    data: {
      labels: ["Number of Stops", "Total Distance (km)"],
      datasets: [
        {
          label: "BFS",
          data: [bfs.found ? bfs.stop_count : 0, bfs.found ? bfs.total_distance : 0],
          backgroundColor: "rgba(56, 189, 248, 0.85)",
          borderRadius: 8,
        },
        {
          label: "Dijkstra",
          data: [dijkstra.found ? dijkstra.stop_count : 0, dijkstra.found ? dijkstra.total_distance : 0],
          backgroundColor: "rgba(37, 99, 235, 0.85)",
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: tickColor } } },
      scales: {
        x: { ticks: { color: tickColor }, grid: { color: gridColor } },
        y: { beginAtZero: true, ticks: { color: tickColor }, grid: { color: gridColor } },
      },
    },
  });

  if (state.charts.trials) state.charts.trials.destroy();
  const trialLabels = bfs.timing.sample_trial_us.map((_, idx) => `T${idx + 1}`);
  state.charts.trials = new Chart(el("trials-chart"), {
    type: "line",
    data: {
      labels: trialLabels,
      datasets: [
        {
          label: "BFS (\u00b5s)",
          data: bfs.timing.sample_trial_us,
          borderColor: "#38bdf8",
          backgroundColor: "rgba(56, 189, 248, 0.16)",
          tension: 0.25,
        },
        {
          label: "Dijkstra (\u00b5s)",
          data: dijkstra.timing.sample_trial_us,
          borderColor: "#93c5fd",
          borderDash: [6, 4],
          backgroundColor: "rgba(59, 130, 246, 0.16)",
          tension: 0.25,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: { legend: { labels: { color: tickColor } } },
      scales: {
        x: { ticks: { color: tickColor }, grid: { color: gridColor } },
        y: { beginAtZero: true, ticks: { color: tickColor }, grid: { color: gridColor } },
      },
    },
  });
}

async function runRouteSearch(source, destination, trials = 100) {
  const btn = el("btn-find-routes");
  btn.disabled = true;
  btn.querySelector(".btn-label").textContent = "Calculating...";
  try {
    const { ok, data } = await apiFetch("/api/route", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ source, destination, trials }),
    });
    if (!ok) {
      showAlert("route-alert", data.error || "Unable to compute route.", "error");
      return;
    }
    renderRouteReport(data);
  } finally {
    btn.disabled = false;
    btn.querySelector(".btn-label").textContent = "Find Routes";
  }
}

function switchWorkspace(targetName) {
  document.querySelectorAll(".nav-tab").forEach((t) => {
    const active = t.dataset.workspace === targetName;
    t.classList.toggle("active", active);
    t.setAttribute("aria-selected", String(active));
  });
  document.querySelectorAll(".workspace-panel").forEach((panel) => {
    panel.classList.toggle("hidden", panel.id !== `ws-${targetName}`);
  });

  if (targetName === "optimiser" && state.map) {
    setTimeout(() => state.map.invalidateSize(), 120);
  }
  if (targetName === "analysis" && state.lastReport) {
    renderCharts(state.lastReport);
  }
}

function bindEvents() {
  initCombobox("start-stop");
  initCombobox("end-stop");

  document.querySelectorAll(".nav-tab").forEach((tab) => {
    tab.addEventListener("click", () => switchWorkspace(tab.dataset.workspace));
  });

  el("route-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    await runRouteSearch(
      el("start-stop").value,
      el("end-stop").value,
      Number(el("trials-select").value)
    );
  });

  el("btn-swap-stops").addEventListener("click", () => {
    const a = el("start-stop").value;
    const b = el("end-stop").value;
    setComboboxSelection("start-stop", b);
    setComboboxSelection("end-stop", a);
  });

  el("btn-demo-diverge").addEventListener("click", async () => {
    setComboboxSelection("start-stop", "ZL5YEBLN");
    setComboboxSelection("end-stop", "F8AD3SAA");
    await runRouteSearch("ZL5YEBLN", "F8AD3SAA", Number(el("trials-select").value));
    showToast("Loaded Majestic to Electronic City comparison");
  });

  document.querySelectorAll(".chip-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      document.querySelectorAll(".chip-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      setComboboxSelection("start-stop", btn.dataset.src);
      setComboboxSelection("end-stop", btn.dataset.dst);
      await runRouteSearch(btn.dataset.src, btn.dataset.dst, Number(el("trials-select").value));
    });
  });

  // Visualisation Zoom Mode
  el("btn-zoom-route").addEventListener("click", () => {
    state.zoomMode = "route";
    el("btn-zoom-route").classList.add("active");
    el("btn-zoom-city").classList.remove("active");
    drawSvgGraph();
    drawLeafletMap();
  });

  el("btn-zoom-city").addEventListener("click", () => {
    state.zoomMode = "city";
    el("btn-zoom-city").classList.add("active");
    el("btn-zoom-route").classList.remove("active");
    drawSvgGraph();
    drawLeafletMap();
  });

  // Visualisation View Toggle
  el("btn-view-svg").addEventListener("click", () => {
    el("btn-view-svg").classList.add("active");
    el("btn-view-map").classList.remove("active");
    el("svg-viz-container").classList.remove("hidden");
    el("map-viz-container").classList.add("hidden");
  });

  el("btn-view-map").addEventListener("click", () => {
    el("btn-view-map").classList.add("active");
    el("btn-view-svg").classList.remove("active");
    el("map-viz-container").classList.remove("hidden");
    el("svg-viz-container").classList.add("hidden");
    if (state.map) setTimeout(() => state.map.invalidateSize(), 120);
  });

  // Network browser subtabs
  document.querySelectorAll(".subtab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".subtab").forEach((t) => t.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.add("hidden"));
      tab.classList.add("active");
      el(tab.dataset.tab).classList.remove("hidden");
    });
  });

  // Unified filter for stops, edges, and adjacency view
  el("stop-search").addEventListener("input", async (e) => {
    const q = e.target.value.trim();
    const term = q.toLowerCase();
    const { data } = await apiFetch(`/api/stops?q=${encodeURIComponent(q)}`);
    renderStopsTable(data.stops);

    if (!term) {
      renderEdgesTable(state.edges);
      renderAdjacencyView(state.adjacency);
    } else {
      const filteredEdges = state.edges.filter(
        (edge) =>
          edge.source.toLowerCase().includes(term) ||
          edge.destination.toLowerCase().includes(term) ||
          edge.source_name.toLowerCase().includes(term) ||
          edge.destination_name.toLowerCase().includes(term) ||
          (edge.routes || []).some((r) => r.toLowerCase().includes(term))
      );
      renderEdgesTable(filteredEdges);

      const matchedIds = new Set(data.stops.map((s) => s.id));
      const filteredAdj = Object.fromEntries(
        Object.entries(state.adjacency).filter(([sid]) => matchedIds.has(sid))
      );
      renderAdjacencyView(filteredAdj);
    }
  });

  // Add bus stop
  el("add-stop-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const { ok, data } = await apiFetch("/api/stops", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        id: el("new-stop-id").value,
        name: el("new-stop-name").value,
        zone: el("new-stop-zone").value,
        lat: Number(el("new-stop-lat").value),
        lng: Number(el("new-stop-lng").value),
      }),
    });
    if (!ok) {
      showAlert("network-feedback", data.error, "error");
      showToast(data.error, true);
      return;
    }
    showAlert("network-feedback", data.message, "success");
    showToast(data.message);
    e.target.reset();
    el("new-stop-zone").value = "Custom";
    el("new-stop-lat").value = "12.9716";
    el("new-stop-lng").value = "77.5946";
    await loadNetwork();
  });

  // Add connection
  el("add-edge-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const { ok, data } = await apiFetch("/api/connections", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        source: el("edge-source").value,
        destination: el("edge-dest").value,
        distance: Number(el("edge-distance").value),
      }),
    });
    if (!ok) {
      showAlert("network-feedback", data.error, "error");
      showToast(data.error, true);
      return;
    }
    showAlert("network-feedback", data.message, "success");
    showToast(data.message);
    el("edge-distance").value = "";
    await loadNetwork();
  });

  // Reset network
  el("btn-reset-network").addEventListener("click", async () => {
    const { data } = await apiFetch("/api/network/reset", { method: "POST" });
    showAlert("network-feedback", data.message, "success");
    showToast(data.message);
    await loadNetwork();
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  bindEvents();
  await loadNetwork();
  await runRouteSearch("ZL5YEBLN", "F8AD3SAA", 100);
});

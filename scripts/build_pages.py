"""Build a static dist/ bundle for GitHub Pages deployment."""

from __future__ import annotations

import json
import shutil
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    dist = root / "dist"
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)

    raw = json.loads((root / "data" / "bmtc_network.json").read_text(encoding="utf-8"))
    stats = {
        "total_stops": len(raw["stops"]),
        "total_connections": len(raw["connections"]),
        "total_routes": len(raw["routes"]),
    }
    disclaimer = raw["dataset_info"]["disclaimer"]

    html = (root / "templates" / "index.html").read_text(encoding="utf-8")
    replacements = {
        "{{ url_for('static', filename='css/style.css') }}": "./static/css/style.css",
        "{{ url_for('static', filename='js/static_adapter.js') }}": "./static/js/static_adapter.js",
        "{{ url_for('static', filename='js/main.js') }}": "./static/js/main.js",
        "{{ stats.total_stops }}": str(stats["total_stops"]),
        "{{ stats.total_connections }}": str(stats["total_connections"]),
        "{{ stats.total_routes }}": str(stats["total_routes"]),
        "{{ dataset_info.disclaimer }}": disclaimer,
    }
    for old, new in replacements.items():
        html = html.replace(old, new)

    if "{{" in html:
        raise RuntimeError("Unrendered Jinja template placeholders remain in dist/index.html")

    (dist / "index.html").write_text(html, encoding="utf-8")
    shutil.copytree(root / "static", dist / "static")
    (dist / "data").mkdir(parents=True)
    shutil.copy2(root / "data" / "bmtc_network.json", dist / "data" / "bmtc_network.json")
    print(f"Built static GitHub Pages bundle in {dist}")


if __name__ == "__main__":
    main()

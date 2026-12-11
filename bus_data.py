"""Bengaluru BMTC bus network dataset loader for City Bus Route Optimiser.

Loads verified Bengaluru Metropolitan Transport Corporation (BMTC) stops,
route metadata, and consecutive stop connections from data/bmtc_network.json.
Data is kept isolated from graph and algorithm logic.
"""

from __future__ import annotations

import json
from pathlib import Path

_DATA_FILE = Path(__file__).resolve().parent / "data" / "bmtc_network.json"

with _DATA_FILE.open("r", encoding="utf-8") as _fh:
    _RAW_DATA = json.load(_fh)

DATASET_INFO = _RAW_DATA["dataset_info"]
BMTC_ROUTES = _RAW_DATA["routes"]
BMTC_STOPS = _RAW_DATA["stops"]
BMTC_CONNECTIONS = _RAW_DATA["connections"]

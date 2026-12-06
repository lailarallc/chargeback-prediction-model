"""The rates shown on screen beside the preventable estimate equal the rates
the pipeline uses (src/pipeline/roadmap.py PREVENTABILITY_FRACTIONS)."""

import json
from pathlib import Path

from src.pipeline.roadmap import PREVENTABILITY_FRACTIONS

DISPLAY = Path(__file__).resolve().parent.parent / "frontend" / "src" / "assumedRates.json"


def test_display_rates_match_pipeline():
    groups = json.loads(DISPLAY.read_text(encoding="utf-8"))["groups"]
    shown = {a: g["rate"] for g in groups for a in g["archetypes"]}
    listed = [a for g in groups for a in g["archetypes"]]
    assert len(listed) == len(set(listed)), "an archetype is listed twice"
    assert shown == PREVENTABILITY_FRACTIONS

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Dict, List, Tuple

from dateutil import parser
from flask import Flask, abort, render_template, request

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "municipalities.json"


def load_data() -> Dict[str, dict]:
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Kon data bestand niet vinden: {DATA_FILE}")
    with DATA_FILE.open(encoding="utf-8") as handle:
        return json.load(handle)


def parse_pickup_dates(raw_dates: List[str]) -> List[date]:
    parsed: List[date] = []
    for raw in raw_dates:
        try:
            parsed_date = parser.isoparse(raw).date()
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Ongeldige datum '{raw}' in afvalkalender") from exc
        parsed.append(parsed_date)
    parsed.sort()
    return parsed


def upcoming_for_container(container: dict, today: date) -> Tuple[List[date], List[Tuple[date, str]]]:
    pickups = parse_pickup_dates(container.get("pickup_dates", []))
    upcoming = [pickup for pickup in pickups if pickup >= today]
    all_events = [(pickup, container["type"]) for pickup in pickups]
    return upcoming, all_events


def build_schedule(zone: dict, today: date) -> Tuple[List[dict], List[Tuple[date, str]]]:
    upcoming_summary: List[dict] = []
    events: List[Tuple[date, str]] = []
    for container in zone.get("containers", []):
        upcoming, all_events = upcoming_for_container(container, today)
        events.extend(all_events)
        upcoming_summary.append(
            {
                "type": container["type"],
                "description": container.get("description", ""),
                "upcoming": upcoming[:3],
            }
        )
    events.sort(key=lambda item: item[0])
    return upcoming_summary, events


def format_days_until(target: date, today: date) -> str:
    delta = (target - today).days
    if delta == 0:
        return "vandaag"
    if delta == 1:
        return "morgen"
    if delta < 0:
        return f"{abs(delta)} dagen geleden"
    return f"over {delta} dagen"


def create_app() -> Flask:
    app = Flask(__name__)

    @app.context_processor
    def inject_utils():
        return {"format_days_until": format_days_until, "today": date.today()}

    @app.route("/")
    def index():
        data = load_data()
        municipalities = sorted(data.keys())
        selected_municipality = request.args.get("municipality") or municipalities[0]
        if selected_municipality not in data:
            abort(404, description="Gemeente niet gevonden")

        municipality_data = data[selected_municipality]
        zones = sorted(municipality_data.get("zones", {}).keys())
        if not zones:
            abort(404, description="Geen zones voor deze gemeente")

        selected_zone = request.args.get("zone") or zones[0]
        if selected_zone not in municipality_data["zones"]:
            abort(404, description="Zone niet gevonden")

        zone_data = municipality_data["zones"][selected_zone]
        today_date = date.today()
        upcoming_containers, all_events = build_schedule(zone_data, today_date)

        return render_template(
            "index.html",
            municipalities=municipalities,
            selected_municipality=selected_municipality,
            zones=zones,
            selected_zone=selected_zone,
            upcoming_containers=upcoming_containers,
            all_events=all_events,
            sorting_guidelines=municipality_data.get("sorting_guidelines", {}),
            recycling_points=municipality_data.get("recycling_points", []),
            alerts=municipality_data.get("alerts", []),
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, List

from .models import CollectionPoint, CollectionSchedule, WasteStream


class Storage:
    """Simple JSON based storage for the waste collection application."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._write({"collection_points": [], "waste_streams": [], "schedules": []})

    def _read(self) -> Dict[str, List[dict]]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, data: Dict[str, List[dict]]) -> None:
        self.path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def load_points(self) -> List[CollectionPoint]:
        return [CollectionPoint(**item) for item in self._read()["collection_points"]]

    def save_points(self, points: List[CollectionPoint]) -> None:
        data = self._read()
        data["collection_points"] = [asdict(point) for point in points]
        self._write(data)

    def load_streams(self) -> List[WasteStream]:
        return [WasteStream(**item) for item in self._read()["waste_streams"]]

    def save_streams(self, streams: List[WasteStream]) -> None:
        data = self._read()
        data["waste_streams"] = [asdict(stream) for stream in streams]
        self._write(data)

    def load_schedules(self) -> List[CollectionSchedule]:
        return [CollectionSchedule.from_dict(item) for item in self._read()["schedules"]]

    def save_schedules(self, schedules: List[CollectionSchedule]) -> None:
        data = self._read()
        data["schedules"] = [schedule.as_dict() for schedule in schedules]
        self._write(data)

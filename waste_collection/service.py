from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable, List, Optional

from .models import CollectionPoint, CollectionSchedule, WasteStream
from .storage import Storage


class WasteCollectionService:
    """High level API for the waste collection application."""

    def __init__(self, storage_path: Path) -> None:
        self.storage = Storage(storage_path)

    # --- Waste Streams -------------------------------------------------
    def add_waste_stream(self, name: str, description: str, frequency: str) -> WasteStream:
        streams = self.storage.load_streams()
        if any(stream.name == name for stream in streams):
            raise ValueError(f"Waste stream '{name}' bestaat al.")
        stream = WasteStream(name=name, description=description, collection_frequency=frequency)
        streams.append(stream)
        self.storage.save_streams(streams)
        return stream

    def list_waste_streams(self) -> List[WasteStream]:
        return self.storage.load_streams()

    # --- Collection Points ---------------------------------------------
    def add_collection_point(
        self, identifier: str, address: str, city: str, postal_code: str, notes: Optional[str] = None
    ) -> CollectionPoint:
        points = self.storage.load_points()
        if any(point.identifier == identifier for point in points):
            raise ValueError(f"Inzamelpunt '{identifier}' bestaat al.")
        point = CollectionPoint(
            identifier=identifier, address=address, city=city, postal_code=postal_code, notes=notes
        )
        points.append(point)
        self.storage.save_points(points)
        return point

    def list_collection_points(self) -> List[CollectionPoint]:
        return self.storage.load_points()

    # --- Schedules -----------------------------------------------------
    def schedule_collection(
        self, point_id: str, waste_stream: str, collection_time: datetime, notes: Optional[str] = None
    ) -> CollectionSchedule:
        points = self.storage.load_points()
        streams = self.storage.load_streams()
        if not any(point.identifier == point_id for point in points):
            raise ValueError(f"Onbekend inzamelpunt '{point_id}'.")
        if not any(stream.name == waste_stream for stream in streams):
            raise ValueError(f"Onbekende afvalstroom '{waste_stream}'.")

        schedule = CollectionSchedule(
            point_id=point_id,
            waste_stream=waste_stream,
            collection_time=collection_time,
            notes=notes,
        )
        schedules = self.storage.load_schedules()
        schedules.append(schedule)
        schedules.sort(key=lambda item: item.collection_time)
        self.storage.save_schedules(schedules)
        return schedule

    def list_schedules(self, *, point_id: Optional[str] = None) -> List[CollectionSchedule]:
        schedules = self.storage.load_schedules()
        if point_id is None:
            return schedules
        return [schedule for schedule in schedules if schedule.point_id == point_id]

    def upcoming_collections(
        self, *, point_id: Optional[str] = None, waste_stream: Optional[str] = None, within_days: int = 30
    ) -> List[CollectionSchedule]:
        schedules = self.list_schedules(point_id=point_id)
        now = datetime.now()
        limit = now + timedelta(days=within_days)
        filtered = [schedule for schedule in schedules if now <= schedule.collection_time <= limit]
        if waste_stream is not None:
            filtered = [schedule for schedule in filtered if schedule.waste_stream == waste_stream]
        return filtered

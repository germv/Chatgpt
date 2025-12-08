from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass(slots=True)
class WasteStream:
    """Description of a waste stream, e.g. plastic, paper or organic waste."""

    name: str
    description: str
    collection_frequency: str


@dataclass(slots=True)
class CollectionPoint:
    """Location where waste can be collected."""

    identifier: str
    address: str
    city: str
    postal_code: str
    notes: Optional[str] = None


@dataclass(slots=True)
class CollectionSchedule:
    """Scheduled waste collection event."""

    point_id: str
    waste_stream: str
    collection_time: datetime
    notes: Optional[str] = None

    def as_dict(self) -> dict:
        """Return a JSON serialisable representation of the schedule."""

        return {
            "point_id": self.point_id,
            "waste_stream": self.waste_stream,
            "collection_time": self.collection_time.isoformat(),
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CollectionSchedule":
        return cls(
            point_id=data["point_id"],
            waste_stream=data["waste_stream"],
            collection_time=datetime.fromisoformat(data["collection_time"]),
            notes=data.get("notes"),
        )

"""
Timeline Intelligence Workbench
Core Data Models: TimelineItem, EventMarker, Relationship, and Timeline.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Union


def parse_date(value: Union[str, date, None]) -> Optional[date]:
    """Parse string (YYYY, YYYY-MM, or YYYY-MM-DD) into date. None if open-ended."""
    if value is None:
        return None
    if isinstance(value, date):
        return value
    val = value.strip()
    if not val or val.lower() in ("present", "now", "ongoing", "none"):
        return None
    
    # Try YYYY-MM-DD
    try:
        return datetime.strptime(val, "%Y-%m-%d").date()
    except ValueError:
        pass
    
    # Try YYYY-MM
    try:
        return datetime.strptime(val, "%Y-%m").date()
    except ValueError:
        pass
    
    # Try YYYY
    try:
        year = int(val)
        return date(year, 1, 1)
    except ValueError:
        pass
        
    raise ValueError(f"Cannot parse date from: {value!r}. Expected YYYY, YYYY-MM, or YYYY-MM-DD.")


@dataclass
class EventMarker:
    """A milestone, achievement, or point-in-time event tied to an item or timeline."""
    id: str
    name: str
    date: date
    item_id: Optional[str] = None
    category: str = "milestone"
    description: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "date": self.date.isoformat(),
            "item_id": self.item_id,
            "category": self.category,
            "description": self.description,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> EventMarker:
        return cls(
            id=data["id"],
            name=data["name"],
            date=parse_date(data["date"]) or date.today(),
            item_id=data.get("item_id"),
            category=data.get("category", "milestone"),
            description=data.get("description", ""),
            metadata=data.get("metadata", {}),
        )


@dataclass
class Relationship:
    """Directed connection between two TimelineItems (e.g., parent-of, worked-on)."""
    source_id: str
    target_id: str
    relation_type: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "relation_type": self.relation_type,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "notes": self.notes,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Relationship:
        return cls(
            source_id=data["source_id"],
            target_id=data["target_id"],
            relation_type=data["relation_type"],
            start_date=parse_date(data.get("start_date")),
            end_date=parse_date(data.get("end_date")),
            notes=data.get("notes", ""),
            metadata=data.get("metadata", {}),
        )


@dataclass
class TimelineItem:
    """Canonical timeline span representing an entity's lifespan, tenure, or duration."""
    id: str
    name: str
    category: str
    start_date: date
    end_date: Optional[date] = None
    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    events: List[EventMarker] = field(default_factory=list)

    @property
    def is_ongoing(self) -> bool:
        return self.end_date is None

    def effective_end(self, default_date: Optional[date] = None) -> date:
        return self.end_date or default_date or date.today()

    def duration_days(self, as_of: Optional[date] = None) -> int:
        return (self.effective_end(as_of) - self.start_date).days

    def duration_years(self, as_of: Optional[date] = None) -> float:
        return self.duration_days(as_of) / 365.2425

    def age_at(self, target_date: date) -> Optional[int]:
        """Compute integer age in completed years at a specific date."""
        if target_date < self.start_date:
            return None
        if self.end_date and target_date > self.end_date:
            return None
        years = target_date.year - self.start_date.year
        if (target_date.month, target_date.day) < (self.start_date.month, self.start_date.day):
            years -= 1
        return max(0, years)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "category": self.category,
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "notes": self.notes,
            "metadata": self.metadata,
            "events": [e.to_dict() for e in self.events],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> TimelineItem:
        start = parse_date(data["start_date"])
        if not start:
            raise ValueError(f"start_date is required for TimelineItem: {data}")
        events = [EventMarker.from_dict(e) for e in data.get("events", [])]
        return cls(
            id=data["id"],
            name=data["name"],
            category=data.get("category", "custom"),
            start_date=start,
            end_date=parse_date(data.get("end_date")),
            notes=data.get("notes", ""),
            metadata=data.get("metadata", {}),
            events=events,
        )


@dataclass
class Timeline:
    """Top-level container for a project timeline, items, events, and relationships."""
    title: str
    description: str = ""
    items: List[TimelineItem] = field(default_factory=list)
    relationships: List[Relationship] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_item(self, item: TimelineItem) -> None:
        self.items.append(item)

    def add_relationship(self, rel: Relationship) -> None:
        self.relationships.append(rel)

    def get_item(self, item_id: str) -> Optional[TimelineItem]:
        for item in self.items:
            if item.id == item_id:
                return item
        return None

    @property
    def start_date(self) -> date:
        if not self.items:
            return date.today()
        return min(item.start_date for item in self.items)

    @property
    def end_date(self) -> date:
        if not self.items:
            return date.today()
        return max(item.effective_end() for item in self.items)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "title": self.title,
            "description": self.description,
            "metadata": self.metadata,
            "items": [item.to_dict() for item in self.items],
            "relationships": [rel.to_dict() for rel in self.relationships],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> Timeline:
        items = [TimelineItem.from_dict(d) for d in data.get("items", [])]
        relationships = [Relationship.from_dict(d) for d in data.get("relationships", [])]
        return cls(
            title=data.get("title", "Untitled Timeline"),
            description=data.get("description", ""),
            items=items,
            relationships=relationships,
            metadata=data.get("metadata", {}),
        )

    @classmethod
    def from_json(cls, json_str: str) -> Timeline:
        data = json.loads(json_str)
        return cls.from_dict(data)

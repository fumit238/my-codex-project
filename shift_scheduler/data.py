from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Set


@dataclass(frozen=True)
class Shift:
    """Represents a single shift that must be staffed."""

    identifier: str
    day: str
    label: str
    required: int = 1
    tags: Set[str] = field(default_factory=set)


@dataclass
class Employee:
    """Represents a worker who can be assigned to shifts."""

    name: str
    availability: Set[str]
    max_shifts: Optional[int] = None
    min_shifts: int = 0
    tags: Set[str] = field(default_factory=set)
    preferred_shifts: Set[str] = field(default_factory=set)

    def is_available(self, shift_id: str) -> bool:
        return shift_id in self.availability

    def preference_score(self, shift_id: str) -> int:
        return 1 if shift_id in self.preferred_shifts else 0


@dataclass
class ScheduleEntry:
    shift: Shift
    employees: List[str]


class SchedulingError(RuntimeError):
    """Raised when the schedule cannot be created with the provided constraints."""


def load_employees(raw_employees: Iterable[dict]) -> List[Employee]:
    employees: List[Employee] = []
    for payload in raw_employees:
        employees.append(
            Employee(
                name=payload["name"],
                availability=set(payload.get("availability", [])),
                max_shifts=payload.get("max_shifts"),
                min_shifts=payload.get("min_shifts", 0),
                tags=set(payload.get("tags", [])),
                preferred_shifts=set(payload.get("preferred_shifts", [])),
            )
        )
    return employees


def load_shifts(raw_shifts: Iterable[dict]) -> List[Shift]:
    shifts: List[Shift] = []
    for payload in raw_shifts:
        shifts.append(
            Shift(
                identifier=payload["id"],
                day=payload["day"],
                label=payload.get("label", payload["id"]),
                required=payload.get("required", 1),
                tags=set(payload.get("tags", [])),
            )
        )
    return shifts

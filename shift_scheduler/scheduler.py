from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, Iterable, List, Sequence, Tuple

from .data import Employee, ScheduleEntry, Shift, SchedulingError


@dataclass
class AssignmentState:
    assigned_shifts: int = 0
    assigned_days: Dict[str, int] = None

    def __post_init__(self) -> None:
        if self.assigned_days is None:
            self.assigned_days = defaultdict(int)


def _sort_candidates(candidates: Sequence[Employee], state: Dict[str, AssignmentState], shift: Shift) -> List[Employee]:
    def sort_key(employee: Employee) -> Tuple[int, int, str]:
        employee_state = state[employee.name]
        return (
            employee_state.assigned_shifts,
            -employee.preference_score(shift.identifier),
            employee.name,
        )

    return sorted(candidates, key=sort_key)


def generate_schedule(employees: Iterable[Employee], shifts: Iterable[Shift]) -> List[ScheduleEntry]:
    employees_list = list(employees)
    shifts_list = list(shifts)
    state: Dict[str, AssignmentState] = {employee.name: AssignmentState() for employee in employees_list}
    assignments: Dict[str, List[str]] = {shift.identifier: [] for shift in shifts_list}

    for shift in shifts_list:
        candidates = [
            employee
            for employee in employees_list
            if employee.is_available(shift.identifier)
            and (employee.max_shifts is None or state[employee.name].assigned_shifts < employee.max_shifts)
        ]

        if len(candidates) < shift.required:
            raise SchedulingError(
                f"Not enough available employees for shift '{shift.identifier}' ({shift.day} {shift.label})."
            )

        sorted_candidates = _sort_candidates(candidates, state, shift)

        for employee in sorted_candidates[: shift.required]:
            assignments[shift.identifier].append(employee.name)
            state[employee.name].assigned_shifts += 1
            state[employee.name].assigned_days[shift.day] += 1

    # Verify minimum shifts
    for employee in employees_list:
        employee_state = state[employee.name]
        if employee_state.assigned_shifts < employee.min_shifts:
            raise SchedulingError(
                f"Employee '{employee.name}' was assigned {employee_state.assigned_shifts} shifts "
                f"but requires at least {employee.min_shifts}."
            )

    return [ScheduleEntry(shift=shift, employees=assignments[shift.identifier]) for shift in shifts_list]


def format_schedule(entries: Iterable[ScheduleEntry]) -> str:
    rows: List[List[str]] = []
    headers = ["Day", "Shift", "Required", "Assigned Employees"]
    for entry in entries:
        rows.append(
            [
                entry.shift.day,
                entry.shift.label,
                str(entry.shift.required),
                ", ".join(entry.employees) or "-",
            ]
        )

    column_widths = [max(len(row[idx]) for row in [headers] + rows) for idx in range(len(headers))]

    def format_row(row: List[str]) -> str:
        return " | ".join(value.ljust(column_widths[idx]) for idx, value in enumerate(row))

    divider = "-+-".join("-" * width for width in column_widths)

    formatted_rows = [format_row(headers), divider]
    formatted_rows.extend(format_row(row) for row in rows)
    return "\n".join(formatted_rows)

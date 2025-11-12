"""Shift scheduling utilities for part-time staff."""

from .cli import main
from .data import Employee, Shift
from .scheduler import SchedulingError, format_schedule, generate_schedule

__all__ = [
    "Employee",
    "Shift",
    "SchedulingError",
    "generate_schedule",
    "format_schedule",
    "main",
]

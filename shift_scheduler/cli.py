from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - optional dependency
    yaml = None

from .data import load_employees, load_shifts
from .scheduler import SchedulingError, format_schedule, generate_schedule


def _load_config(path: Path) -> Dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix in {".yaml", ".yml"}:
        if yaml is None:
            raise RuntimeError("PyYAML is required to load YAML files. Please install it and retry.")
        with path.open("r", encoding="utf-8") as stream:
            return yaml.safe_load(stream)
    if suffix == ".json":
        with path.open("r", encoding="utf-8") as stream:
            return json.load(stream)
    raise ValueError(f"Unsupported configuration format: {suffix}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate a weekly shift schedule for part-time staff.")
    parser.add_argument("config", type=Path, help="Path to the schedule configuration file (YAML or JSON).")
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional path to write the generated schedule as CSV.",
    )
    return parser


def save_as_csv(path: Path, config: Dict[str, Any], schedule_output: str) -> None:
    import csv

    shifts = config["shifts"]
    lines = schedule_output.splitlines()[2:]  # skip header and divider

    with path.open("w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["shift_id", "day", "label", "required", "assigned"])
        for shift, line in zip(shifts, lines):
            cells = [cell.strip() for cell in line.split("|")]
            writer.writerow(
                [
                    shift["id"],
                    cells[0],
                    cells[1],
                    cells[2],
                    cells[3],
                ]
            )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config_path = args.config
    if not config_path.exists():
        parser.error(f"Configuration file '{config_path}' does not exist.")

    config = _load_config(config_path)
    employees = load_employees(config.get("employees", []))
    shifts = load_shifts(config.get("shifts", []))

    try:
        schedule = generate_schedule(employees, shifts)
    except SchedulingError as exc:
        parser.error(str(exc))

    output = format_schedule(schedule)
    print(output)

    if args.output:
        save_as_csv(args.output, config, output)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

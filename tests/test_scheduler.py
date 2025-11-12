from shift_scheduler.data import Employee, Shift
from shift_scheduler.scheduler import SchedulingError, generate_schedule


def test_generate_schedule_assigns_all_required_slots():
    employees = [
        Employee(name="A", availability={"s1", "s2"}, max_shifts=2),
        Employee(name="B", availability={"s1"}, max_shifts=1),
        Employee(name="C", availability={"s2"}, max_shifts=1),
    ]
    shifts = [
        Shift(identifier="s1", day="Mon", label="Morning", required=2),
        Shift(identifier="s2", day="Tue", label="Evening", required=1),
    ]

    schedule = generate_schedule(employees, shifts)
    assignments = {entry.shift.identifier: entry.employees for entry in schedule}

    assert len(assignments["s1"]) == 2
    assert len(assignments["s2"]) == 1
    assert set(assignments["s1"]).issubset({"A", "B"})
    assert assignments["s2"] == ["A"] or assignments["s2"] == ["C"]


def test_generate_schedule_raises_when_insufficient_staff():
    employees = [Employee(name="A", availability={"s1"}, max_shifts=1)]
    shifts = [Shift(identifier="s1", day="Mon", label="Morning", required=2)]

    try:
        generate_schedule(employees, shifts)
    except SchedulingError as exc:
        assert "Not enough available employees" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected SchedulingError to be raised")

from datetime import date, datetime, timedelta
from pawpal_system import Owner, Pet, Task, Scheduler, ScheduledItem


def make_owner(minutes=120):
    """Helper: build an owner with one empty pet."""
    owner = Owner("Jordan", available_minutes=minutes)
    pet = Pet("Mochi")
    owner.add_pet(pet)
    return owner, pet


def test_add_task_increases_count():
    _, pet = make_owner()
    pet.add_task(Task("Walk", 20))
    assert len(pet.tasks) == 1


def test_priority_sorting():
    owner, pet = make_owner()
    pet.add_task(Task("Low", 10, "low"))
    pet.add_task(Task("High", 10, "high"))
    plan, _ = Scheduler(owner).build_plan()
    assert plan[0].task.title == "High"


def test_daily_task_recurs_next_day():
    task = Task("Feed", 10, frequency="daily", due_date=date.today())
    next_task = task.mark_complete()
    assert task.completed is True
    assert next_task.due_date == date.today() + timedelta(days=1)


def test_one_time_task_does_not_recur():
    assert Task("Vet visit", 30).mark_complete() is None


def test_skips_tasks_over_time_budget():
    owner, pet = make_owner(minutes=30)
    pet.add_task(Task("Walk", 30, "high"))
    pet.add_task(Task("Play", 20, "low"))
    plan, skipped = Scheduler(owner).build_plan()
    assert len(plan) == 1
    assert len(skipped) == 1


def test_generated_plan_has_no_overlaps():
    owner, pet = make_owner()
    for name in ("A", "B", "C"):
        pet.add_task(Task(name, 15, preferred_time="08:00"))
    plan, _ = Scheduler(owner).build_plan()
    assert Scheduler.detect_conflicts(plan) == []


def test_detect_conflicts_flags_overlap():
    task = Task("X", 30)
    first = ScheduledItem("Mochi", task, datetime(2026, 1, 1, 8, 0), datetime(2026, 1, 1, 8, 30), "")
    second = ScheduledItem("Mochi", task, datetime(2026, 1, 1, 8, 15), datetime(2026, 1, 1, 8, 45), "")
    assert len(Scheduler.detect_conflicts([first, second])) == 1


def test_pet_with_no_tasks_gives_empty_plan():
    owner, _ = make_owner()
    assert Scheduler(owner).build_plan() == ([], [])
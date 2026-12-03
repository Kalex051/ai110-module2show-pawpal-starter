from __future__ import annotations
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Optional

PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2}


@dataclass
class Task:
    title: str
    duration_minutes: int
    priority: str = "medium"          # low | medium | high
    frequency: str = "once"           # once | daily | weekly
    due_date: date = field(default_factory=date.today)
    preferred_time: Optional[str] = None   # "HH:MM"
    completed: bool = False

    def mark_complete(self) -> Optional["Task"]:
        """Mark done. For recurring tasks, return the next occurrence."""
        self.completed = True
        step = {"daily": 1, "weekly": 7}.get(self.frequency)
        if step is None:
            return None
        return Task(self.title, self.duration_minutes, self.priority,
                    self.frequency, self.due_date + timedelta(days=step),
                    self.preferred_time)


@dataclass
class Pet:
    name: str
    species: str = "dog"
    tasks: list[Task] = field(default_factory=list)

    def add_task(self, task: Task) -> None:
        self.tasks.append(task)

    def remove_task(self, title: str) -> None:
        self.tasks = [t for t in self.tasks if t.title != title]


@dataclass
class Owner:
    name: str
    available_minutes: int = 120
    day_start: str = "08:00"
    pets: list[Pet] = field(default_factory=list)

    def add_pet(self, pet: Pet) -> None:
        self.pets.append(pet)

    def all_tasks(self) -> list[tuple[Pet, Task]]:
        return [(p, t) for p in self.pets for t in p.tasks]


@dataclass
class ScheduledItem:
    pet_name: str
    task: Task
    start: datetime
    end: datetime
    reason: str


class Scheduler:
    def __init__(self, owner: Owner):
        self.owner = owner

    def filter_tasks(self, pet_name: Optional[str] = None,
                     completed: Optional[bool] = None):
        pairs = self.owner.all_tasks()
        if pet_name is not None:
            pairs = [(p, t) for p, t in pairs if p.name == pet_name]
        if completed is not None:
            pairs = [(p, t) for p, t in pairs if t.completed == completed]
        return pairs

    def sort_tasks(self, pairs):
        """Priority first, then preferred time (None last), then shortest."""
        return sorted(pairs, key=lambda pt: (
            PRIORITY_RANK[pt[1].priority],
            pt[1].preferred_time or "99:99",
            pt[1].duration_minutes,
        ))

    def build_plan(self, day: Optional[date] = None):
        """Return (scheduled_items, skipped) where skipped = [(pet, task, reason)]."""
        day = day or date.today()
        pending = [(p, t) for p, t in self.filter_tasks(completed=False)
                   if t.due_date <= day]
        h, m = map(int, self.owner.day_start.split(":"))
        cursor = datetime.combine(day, datetime.min.time()).replace(hour=h, minute=m)

        plan, skipped, used = [], [], 0
        for pet, task in self.sort_tasks(pending):
            if used + task.duration_minutes > self.owner.available_minutes:
                skipped.append((pet, task,
                    f"Not enough time left ({self.owner.available_minutes - used} min)."))
                continue
            start = cursor
            if task.preferred_time:
                ph, pm = map(int, task.preferred_time.split(":"))
                pref = start.replace(hour=ph, minute=pm)
                start = max(start, pref)
            end = start + timedelta(minutes=task.duration_minutes)
            reason = (f"{task.priority.capitalize()} priority"
                      + (f", preferred at {task.preferred_time}" if task.preferred_time else "")
                      + f", {task.duration_minutes} min.")
            plan.append(ScheduledItem(pet.name, task, start, end, reason))
            cursor = end
            used += task.duration_minutes
        return plan, skipped

    @staticmethod
    def detect_conflicts(items: list[ScheduledItem]) -> list[tuple[ScheduledItem, ScheduledItem]]:
        ordered = sorted(items, key=lambda i: i.start)
        return [(a, b) for a, b in zip(ordered, ordered[1:]) if b.start < a.end]
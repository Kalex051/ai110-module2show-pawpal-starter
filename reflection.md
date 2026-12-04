# PawPal+ Reflection

## 1. System Design

**Initial design.** I started by deciding what "things" the app needed to keep track of. I ended up with five classes:

- `Task`: one care activity, with a title, duration, priority, how often it repeats, a due date, an optional preferred time, and whether it is done.
- `Pet`: a name, a species, and a list of its tasks.
- `Owner`: a name, how many minutes they have today, when their day starts, and a list of pets.
- `ScheduledItem`: one row of the finished plan (which pet, which task, start time, end time, and the reason it was placed there).
- `Scheduler`: the class that takes an owner and builds the daily plan.

An Owner has Pets, a Pet has Tasks, and the Scheduler works from the Owner. I kept the logic in `pawpal_system.py` and kept Streamlit out of it, so the same logic could be run from `main.py`, from tests, and from the app.

**Design changes.** My first idea was to store the start time and the explanation directly on each `Task`. I changed that and added `ScheduledItem`, because a task describes work that needs doing, while a scheduled item describes where it landed on one particular day. Keeping them separate meant a recurring task could stay the same while each day's plan was new. I also added `frequency`, `due_date`, and `preferred_time` to `Task` once I decided to support recurring tasks and soft time preferences, and I made `detect_conflicts` a static method since it only needs a list of items, not a particular scheduler.

## 2. Scheduling Logic and Tradeoffs

**How the scheduler decides.** `build_plan` collects tasks that are not completed and are due today or earlier. It sorts them by priority (high first), then by preferred time, then by shortest duration. Then it places them back to back starting at the owner's day start, stopping a task from being added if it would push the total past the owner's available minutes. Skipped tasks are returned with a reason, and every scheduled task carries a short explanation, such as "High priority, preferred at 08:00, 30 min."

**Tradeoff: greedy by priority.** The scheduler is greedy. It works through tasks in priority order and takes each one that fits. That is simple and easy to explain to the user, but it is not guaranteed to be the best use of limited time. A long high-priority task can use up minutes that would have fit several smaller tasks. I chose predictability and clear reasoning over perfect optimization, because a pet owner needs to understand why the plan looks the way it does.

**Other limits I accepted.** A preferred time can only push a task later, never earlier, and gaps between tasks do not count against the owner's available minutes. Because tasks are placed one after another, the generated plan does not create overlaps. `detect_conflicts` is there for checking plans that contain manually set times. The Streamlit app currently lets the user set priority and repetition but does not expose preferred times or a "mark complete" button, so those features are covered in the logic and tests but not in the interface. 

## 3. Testing and Verification

I wrote eight pytest tests covering: adding a task to a pet, priority sorting, a daily task creating tomorrow's task when completed, a one time task not recurring, skipping tasks that exceed the time budget, the generated plan having no overlaps, `detect_conflicts` catching two overlapping items, and a pet with no tasks producing an empty plan. All eight passed. I also ran `main.py` to check a realistic day by eye, then clicked through the Streamlit app and tried edge cases such as generating a schedule with no tasks, adding a pet with a blank name, and adding a duplicate pet name. Each showed a warning instead of crashing. I would have less confidence in behavior across multiple pets with competing tasks, since my tests mostly use a single pet.

## 4. AI Collaboration

I used Claude as a guide throughout the project. It suggested the class structure and UML, wrote the first version of `pawpal_system.py`, the tests, and the Streamlit code, and walked me through Git, my virtual environment, and fixing a nested folder mistake during setup. I did not accept the code on trust. I ran `main.py` to see the plan, ran pytest to confirm each behavior, and used the app myself with normal and edge case inputs. 

What worked well was asking for step-by-step explanations and then confirming each step ran before moving on. What I would do differently is read through the generated logic more closely before building on top of it, and write testsing systems or working with AI on this project?

from pawpal_system import Owner, Pet, Task, Scheduler

# 1. Create an owner with 90 minutes available today
owner = Owner("Jordan", available_minutes=90)

# 2. Create a pet and give it tasks
mochi = Pet("Mochi", "dog")
mochi.add_task(Task("Morning walk", 30, "high", "daily", preferred_time="08:00"))
mochi.add_task(Task("Feeding", 10, "high", "daily"))
mochi.add_task(Task("Grooming", 45, "low", "weekly"))
mochi.add_task(Task("Play session", 40, "medium"))

# 3. Give the pet to the owner
owner.add_pet(mochi)

# 4. Ask the scheduler to build today's plan
plan, skipped = Scheduler(owner).build_plan()

# 5. Print the results
print(f"Daily plan for {owner.name}:")
for item in plan:
    print(f"  {item.start:%H:%M}-{item.end:%H:%M} {item.pet_name}: {item.task.title} - {item.reason}")

for pet, task, why in skipped:
    print(f"  SKIPPED {pet.name}: {task.title} - {why}")
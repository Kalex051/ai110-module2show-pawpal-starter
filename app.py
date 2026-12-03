import streamlit as st
from pawpal_system import Owner, Pet, Task, Scheduler

st.set_page_config(page_title="PawPal+", page_icon="🐾", layout="centered")

st.title("🐾 PawPal+")
st.caption("A pet care planner: add your pets and tasks, then generate a daily schedule.")

# --- Memory: keep one Owner alive between reruns ---
if "owner" not in st.session_state:
    st.session_state.owner = Owner("Jordan")

owner = st.session_state.owner

# --- Owner info ---
st.subheader("Owner")
owner.name = st.text_input("Owner name", value=owner.name)
owner.available_minutes = st.number_input(
    "Minutes available today", min_value=10, max_value=600, value=owner.available_minutes
)

st.divider()

# --- Add a pet ---
st.subheader("Pets")
with st.form("add_pet", clear_on_submit=True):
    new_pet_name = st.text_input("Pet name")
    new_pet_species = st.selectbox("Species", ["dog", "cat", "other"])
    submitted = st.form_submit_button("Add pet")

if submitted:
    if not new_pet_name.strip():
        st.warning("Please enter a pet name.")
    elif any(p.name.lower() == new_pet_name.strip().lower() for p in owner.pets):
        st.warning(f"You already have a pet named {new_pet_name.strip()}.")
    else:
        owner.add_pet(Pet(new_pet_name.strip(), new_pet_species))

if owner.pets:
    st.write("Your pets: " + ", ".join(f"{p.name} ({p.species})" for p in owner.pets))
else:
    st.info("Add a pet to get started.")
    st.stop()

st.divider()

# --- Add a task ---
st.subheader("Tasks")
pet_choice = st.selectbox("Which pet is this task for?", [p.name for p in owner.pets])

col1, col2, col3, col4 = st.columns(4)
with col1:
    task_title = st.text_input("Task title", value="Morning walk")
with col2:
    duration = st.number_input("Minutes", min_value=1, max_value=240, value=20)
with col3:
    priority = st.selectbox("Priority", ["low", "medium", "high"], index=2)
with col4:
    frequency = st.selectbox("Repeats", ["once", "daily", "weekly"])

if st.button("Add task"):
    if not task_title.strip():
        st.warning("Please enter a task title.")
    else:
        pet = next(p for p in owner.pets if p.name == pet_choice)
        pet.add_task(Task(task_title.strip(), int(duration), priority, frequency))

rows = [
    {
        "pet": pet.name,
        "task": task.title,
        "minutes": task.duration_minutes,
        "priority": task.priority,
        "repeats": task.frequency,
    }
    for pet, task in owner.all_tasks()
]
if rows:
    st.write("Current tasks:")
    st.table(rows)
else:
    st.info("No tasks yet. Add one above.")

st.divider()

# --- Build the schedule ---
st.subheader("Build Schedule")
st.caption("Tasks are ordered by priority, then preferred time, then shortest first.")

if st.button("Generate schedule"):
    plan, skipped = Scheduler(owner).build_plan()

    if not plan and not skipped:
        st.warning("Nothing to schedule. Add some tasks first.")

    for item in plan:
        st.success(
            f"**{item.start:%H:%M} - {item.end:%H:%M}** | {item.pet_name}: {item.task.title}  \n"
            f"_{item.reason}_"
        )

    for pet, task, why in skipped:
        st.error(f"Skipped {pet.name}: {task.title}. {why}")

    conflicts = Scheduler.detect_conflicts(plan)
    if conflicts:
        st.warning(f"{len(conflicts)} time conflict(s) found in this plan.")
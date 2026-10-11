"""Today's workout: built from the log without any input from the user."""
from app.planner import catalogue, workout
from app.planner.progression import SETS_PER_EXERCISE, TARGET_REPS, LoggedSet


def test_empty_log_gives_the_starter_workout_at_starting_weights():
    exercises = catalogue.load()
    plan = workout.build(exercises, {})
    assert [planned.exercise_id for planned in plan] == list(workout.STARTER_EXERCISE_IDS)
    assert all(planned.weight_kg == exercises[planned.exercise_id].start_weight_kg
               for planned in plan)


def test_same_log_gives_the_same_plan():
    exercises = catalogue.load()
    log = {'leg-press': [LoggedSet(weight_kg=40, reps=TARGET_REPS)] * SETS_PER_EXERCISE}
    assert workout.build(exercises, log) == workout.build(exercises, log)

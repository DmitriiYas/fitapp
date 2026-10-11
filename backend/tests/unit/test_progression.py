"""Progression rule: when the working weight goes up and when it stays."""
from app.planner import catalogue
from app.planner.progression import SETS_PER_EXERCISE, TARGET_REPS, LoggedSet, next_weight

LEG_PRESS = catalogue.load()['leg-press']


def test_no_history_starts_at_the_catalogue_weight():
    assert next_weight(LEG_PRESS, []) == LEG_PRESS.start_weight_kg


def test_all_sets_at_target_adds_one_step():
    session = [LoggedSet(weight_kg=50, reps=TARGET_REPS)] * SETS_PER_EXERCISE
    assert next_weight(LEG_PRESS, session) == 50 + LEG_PRESS.weight_step_kg


def test_one_set_short_of_target_keeps_the_weight():
    session = [LoggedSet(weight_kg=50, reps=TARGET_REPS)] * (SETS_PER_EXERCISE - 1)
    session.append(LoggedSet(weight_kg=50, reps=TARGET_REPS - 1))
    assert next_weight(LEG_PRESS, session) == 50


def test_sets_at_a_lower_weight_do_not_count_toward_the_increase():
    session = [LoggedSet(weight_kg=50, reps=TARGET_REPS)] * (SETS_PER_EXERCISE - 1)
    session.append(LoggedSet(weight_kg=45, reps=TARGET_REPS))
    assert next_weight(LEG_PRESS, session) == 50

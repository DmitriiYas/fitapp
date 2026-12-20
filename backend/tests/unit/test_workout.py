"""Next-workout planner: the bundled template is valid, and each weight rule gives its result."""

from datetime import date

import pytest

from app.planner import catalogue
from app.planner.workout import (
    LoggedSet,
    TemplateError,
    load_template,
    parse_template,
    plan_workout,
)

MONDAY = date(2026, 12, 14)
WEDNESDAY = date(2026, 12, 16)
EXERCISES = catalogue.load()
LEG_PRESS = EXERCISES['leg-press']
TEMPLATE = parse_template({'exercises': ['leg-press'], 'sets': 3, 'target_reps': 12}, EXERCISES)


def leg_press_sets(weight_kg: float, reps: list[int], day: date = MONDAY) -> list[LoggedSet]:
    """One leg-press session: a set of `weight_kg` for each entry in `reps`."""
    return [LoggedSet('leg-press', weight_kg, rep_count, day) for rep_count in reps]


def planned_leg_press(log: list[LoggedSet]):
    (planned,) = plan_workout(log, TEMPLATE, EXERCISES)
    return planned


# The bundled template


def test_bundled_template_loads_against_the_catalogue():
    assert load_template().exercises


def test_bundled_template_plans_one_entry_per_exercise_in_order():
    workout = plan_workout([], load_template(), EXERCISES)
    assert [planned.exercise_id for planned in workout] == list(load_template().exercises)


# Rules checked when the template is read


def test_template_with_an_unknown_exercise_is_refused():
    with pytest.raises(TemplateError, match="'no-such-exercise'"):
        parse_template({'exercises': ['no-such-exercise'], 'sets': 3, 'target_reps': 12}, EXERCISES)


def test_template_with_the_same_exercise_twice_is_refused():
    with pytest.raises(TemplateError, match='twice'):
        parse_template(
            {'exercises': ['leg-press', 'leg-press'], 'sets': 3, 'target_reps': 12}, EXERCISES
        )


def test_template_with_zero_sets_names_the_field():
    with pytest.raises(TemplateError, match='field sets'):
        parse_template({'exercises': ['leg-press'], 'sets': 0, 'target_reps': 12}, EXERCISES)


# Sets and reps


def test_every_exercise_gets_the_template_sets_and_reps():
    planned = planned_leg_press([])
    assert (planned.sets, planned.reps) == (3, 12)


# Weight rules


def test_new_exercise_starts_at_the_catalogue_start_weight():
    planned = planned_leg_press([])
    assert planned.weight_kg == LEG_PRESS.start_weight_kg
    assert 'first time' in planned.explanation


def test_all_planned_sets_done_goes_up_one_step():
    planned = planned_leg_press(leg_press_sets(40, [12, 12, 12]))
    assert planned.weight_kg == 40 + LEG_PRESS.weight_step_kg
    assert 'you did all 3 × 12' in planned.explanation


def test_one_set_short_keeps_the_same_weight():
    planned = planned_leg_press(leg_press_sets(40, [12, 12, 11]))
    assert planned.weight_kg == 40
    assert 'again' in planned.explanation


def test_fewer_sets_than_planned_keeps_the_same_weight():
    planned = planned_leg_press(leg_press_sets(40, [12, 12]))
    assert planned.weight_kg == 40


def test_mixed_weights_progress_from_the_lightest_set():
    log = [*leg_press_sets(45, [12]), *leg_press_sets(40, [12, 12])]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 40 + LEG_PRESS.weight_step_kg


def test_only_the_most_recent_session_counts():
    log = [*leg_press_sets(40, [12, 12, 12], MONDAY), *leg_press_sets(50, [10, 9, 8], WEDNESDAY)]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 50


def test_sets_of_other_exercises_are_ignored():
    log = [LoggedSet('chest-press', 30, 12, WEDNESDAY), *leg_press_sets(40, [12, 12, 12])]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 40 + LEG_PRESS.weight_step_kg


def test_same_log_in_any_order_gives_the_same_workout():
    log = [*leg_press_sets(40, [12, 12, 12], MONDAY), *leg_press_sets(45, [12, 11, 12], WEDNESDAY)]
    assert plan_workout(log, TEMPLATE, EXERCISES) == plan_workout(log[::-1], TEMPLATE, EXERCISES)


def test_logged_set_with_negative_reps_is_refused():
    with pytest.raises(ValueError, match='negative'):
        LoggedSet('leg-press', 40, -1, MONDAY)

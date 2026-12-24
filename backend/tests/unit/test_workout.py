"""Next-workout planner: the bundled template is valid, and each weight rule gives its result."""

from datetime import date

import pytest

from app.models import SetRating
from app.planner import catalogue
from app.planner.workout import (
    Feedback,
    LoggedSet,
    TemplateError,
    load_template,
    next_set_weight,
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


def test_mixed_weights_keep_the_heaviest_weight_until_all_sets_are_done_at_it():
    log = [*leg_press_sets(45, [12]), *leg_press_sets(40, [12, 12])]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 45
    assert 'again' in planned.explanation


def test_one_heavy_set_then_lighter_ones_never_lowers_the_weight():
    # KAN-101: this used to plan 45 kg ("you did all 3 × 12"), lower than last time's 50 kg.
    log = [*leg_press_sets(50, [12]), *leg_press_sets(40, [12, 12])]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 50
    assert 'again' in planned.explanation


def test_a_lighter_last_set_keeps_the_working_weight():
    log = [*leg_press_sets(40, [12, 12]), *leg_press_sets(35, [12])]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 40
    assert 'again' in planned.explanation


def test_more_full_sets_than_planned_also_go_up_one_step():
    planned = planned_leg_press(leg_press_sets(45, [12, 12, 12, 12]))
    assert planned.weight_kg == 45 + LEG_PRESS.weight_step_kg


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


# Feedback during a session


def test_too_easy_makes_the_next_set_one_step_heavier():
    assert next_set_weight(LEG_PRESS, 40, Feedback.TOO_EASY) == 40 + LEG_PRESS.weight_step_kg


def test_too_hard_makes_the_next_set_one_step_lighter():
    assert next_set_weight(LEG_PRESS, 40, Feedback.TOO_HARD) == 40 - LEG_PRESS.weight_step_kg


def test_ok_keeps_the_next_set_at_the_same_weight():
    assert next_set_weight(LEG_PRESS, 40, Feedback.OK) == 40


def test_too_hard_never_goes_below_zero():
    assert next_set_weight(LEG_PRESS, LEG_PRESS.weight_step_kg / 2, Feedback.TOO_HARD) == 0


# Feedback carried into the next workout


def test_a_too_hard_set_stops_progression_even_with_all_reps_done():
    log = [
        *leg_press_sets(40, [12, 12]),
        LoggedSet('leg-press', 40, 12, MONDAY, Feedback.TOO_HARD),
    ]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 40
    assert 'too hard' in planned.explanation


def test_a_weight_raised_by_too_easy_holds_until_all_sets_are_done_at_it():
    log = [
        LoggedSet('leg-press', 40, 12, MONDAY, Feedback.TOO_EASY),
        *leg_press_sets(45, [12, 12]),
    ]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 45
    assert 'again' in planned.explanation


def test_a_too_hard_set_keeps_the_lowered_weight():
    log = [
        LoggedSet('leg-press', 40, 12, MONDAY, Feedback.TOO_HARD),
        *leg_press_sets(35, [12, 12]),
    ]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 35
    assert 'too hard' in planned.explanation


def test_a_too_hard_set_in_an_older_session_does_not_count():
    log = [
        LoggedSet('leg-press', 40, 12, MONDAY, Feedback.TOO_HARD),
        *leg_press_sets(40, [12, 12, 12], WEDNESDAY),
    ]
    planned = planned_leg_press(log)
    assert planned.weight_kg == 40 + LEG_PRESS.weight_step_kg


def test_every_stored_set_rating_is_a_planner_feedback():
    assert {rating.value for rating in SetRating} <= {feedback.value for feedback in Feedback}

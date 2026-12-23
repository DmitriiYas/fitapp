"""Character stats from the training log (KAN-58): one test per stat rule."""

from datetime import UTC, datetime, timedelta

import pytest

from app.planner import catalogue
from app.planner.catalogue import MuscleGroup
from app.planner.character import (
    KG_PER_XP,
    XP_PER_LEVEL_STEP,
    LiftedSet,
    character,
    estimate_one_rep_max,
    level_on_curve,
)

NOW = datetime(2026, 12, 22, 18, 0, tzinfo=UTC)
EXERCISES = catalogue.load()


def lifted(exercise_id, weight_kg=40.0, reps=12, *, ago=timedelta(days=3)):
    return LiftedSet(exercise_id, weight_kg, reps, NOW - ago)


def muscles(stats):
    return {muscle.group: muscle for muscle in stats.muscles}


def test_a_new_character_is_level_1_with_no_xp_and_no_fatigue():
    stats = character([], EXERCISES, now=NOW)

    assert stats.xp == 0
    assert stats.level.level == 1
    assert stats.level.next_level_start == XP_PER_LEVEL_STEP
    assert [muscle.group for muscle in stats.muscles] == list(MuscleGroup)
    assert all(muscle.level.level == 1 and muscle.fatigue_percent == 0 for muscle in stats.muscles)
    assert stats.strength == []


def test_xp_is_one_per_10_kg_moved_rounded_down():
    stats = character([lifted('leg-press', 40, 12), lifted('leg-press', 45, 9)], EXERCISES, now=NOW)

    assert KG_PER_XP == 10
    assert stats.xp == (40 * 12 + 45 * 9) // 10  # 885 kg → 88 XP


@pytest.mark.parametrize(
    ('amount', 'level', 'start', 'next_start'),
    [(0, 1, 0, 100), (99, 1, 0, 100), (100, 2, 100, 400), (399, 2, 100, 400), (900, 4, 900, 1600)],
)
def test_levels_start_at_step_times_level_minus_one_squared(amount, level, start, next_start):
    result = level_on_curve(amount, 100)

    assert (result.level, result.level_start, result.next_level_start) == (level, start, next_start)


def test_a_muscle_groups_level_counts_all_its_sets_with_secondary_muscles_as_half():
    log = [lifted('chest-press', ago=timedelta(days=30)) for _ in range(20)]

    groups = muscles(character(log, EXERCISES, now=NOW))

    assert groups[MuscleGroup.CHEST].total_sets == 20
    assert groups[MuscleGroup.CHEST].level.level == 3  # 20 sets: level 3 starts at 5 × 2² = 20
    assert groups[MuscleGroup.TRICEPS].total_sets == 10
    assert groups[MuscleGroup.TRICEPS].level.level == 2
    assert groups[MuscleGroup.CALVES].level.level == 1


def test_strength_is_the_best_epley_estimate_per_exercise():
    log = [lifted('leg-press', 60, 12), lifted('leg-press', 70, 5), lifted('chest-press', 30, 1)]

    strength = {
        item.exercise_id: item.one_rep_max_kg
        for item in character(log, EXERCISES, now=NOW).strength
    }

    assert strength == {'leg-press': 84.0, 'chest-press': 30}


@pytest.mark.parametrize(
    ('weight', 'reps', 'expected'), [(100, 1, 100), (60, 12, 84.0), (60, 0, 0)]
)
def test_epley_estimate(weight, reps, expected):
    assert estimate_one_rep_max(weight, reps) == expected


def test_fatigue_is_100_minus_recovery_and_falls_to_0():
    fresh = muscles(character([lifted('leg-press', ago=timedelta(0))], EXERCISES, now=NOW))
    half = muscles(character([lifted('leg-press', ago=timedelta(hours=24))], EXERCISES, now=NOW))
    rested = muscles(character([lifted('leg-press', ago=timedelta(hours=48))], EXERCISES, now=NOW))

    assert fresh[MuscleGroup.QUADRICEPS].fatigue_percent == 100
    assert half[MuscleGroup.QUADRICEPS].fatigue_percent == 50
    assert rested[MuscleGroup.QUADRICEPS].fatigue_percent == 0


def test_every_logged_set_changes_the_stats():
    one = character([lifted('leg-press')], EXERCISES, now=NOW)
    two = character([lifted('leg-press'), lifted('leg-press')], EXERCISES, now=NOW)

    assert two.xp > one.xp
    assert muscles(two)[MuscleGroup.QUADRICEPS].total_sets == 2


def test_future_sets_and_unknown_exercises_are_ignored():
    log = [lifted('leg-press', ago=-timedelta(hours=1)), lifted('no-such-exercise')]

    stats = character(log, EXERCISES, now=NOW)

    assert stats.xp == 0
    assert stats.strength == []

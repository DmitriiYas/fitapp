"""Weekly volume and recovery per muscle group (planner spec rules 7 and 8, KAN-44)."""

from datetime import UTC, datetime, timedelta

from app.planner import catalogue
from app.planner.catalogue import MuscleGroup
from app.planner.volume import (
    RECOVERY_HOURS,
    WEEKLY_TARGET_SETS,
    DoneSet,
    muscle_statuses,
)

NOW = datetime(2026, 12, 22, 18, 0, tzinfo=UTC)
EXERCISES = catalogue.load()


def sets(exercise_id, count, *, ago):
    return [DoneSet(exercise_id, NOW - ago) for _ in range(count)]


def by_group(statuses):
    return {status.group: status for status in statuses}


def test_all_13_groups_are_listed_even_without_any_set():
    statuses = muscle_statuses([], EXERCISES, now=NOW)

    assert [status.group for status in statuses] == list(MuscleGroup)
    assert all(status.weekly_sets == 0 for status in statuses)
    assert all(status.recovered and status.last_trained_at is None for status in statuses)
    assert all(status.target_sets == WEEKLY_TARGET_SETS for status in statuses)


def test_the_specification_example_counts_secondary_muscles_as_half():
    log = sets('chest-press', 3, ago=timedelta(days=2)) + sets(
        'lat-pulldown', 3, ago=timedelta(days=2)
    )

    weekly = {
        group: status.weekly_sets
        for group, status in by_group(muscle_statuses(log, EXERCISES, now=NOW)).items()
        if status.weekly_sets
    }

    assert weekly == {
        MuscleGroup.CHEST: 3,
        MuscleGroup.FRONT_DELTS: 1.5,
        MuscleGroup.TRICEPS: 1.5,
        MuscleGroup.LATS: 3,
        MuscleGroup.BICEPS: 1.5,
        MuscleGroup.UPPER_BACK: 1.5,
    }


def test_only_the_last_7_days_count_for_volume():
    log = sets('chest-press', 3, ago=timedelta(days=7)) + sets(
        'chest-press', 2, ago=timedelta(days=6, hours=23)
    )

    assert by_group(muscle_statuses(log, EXERCISES, now=NOW))[MuscleGroup.CHEST].weekly_sets == 2


def test_a_group_recovers_over_48_hours_after_its_last_primary_set():
    half_way = sets('chest-press', 1, ago=timedelta(hours=RECOVERY_HOURS / 2))

    chest = by_group(muscle_statuses(half_way, EXERCISES, now=NOW))[MuscleGroup.CHEST]

    assert chest.recovery_percent == 50
    assert not chest.recovered
    assert chest.last_trained_at == NOW - timedelta(hours=RECOVERY_HOURS / 2)


def test_a_group_is_recovered_48_hours_later():
    log = sets('chest-press', 1, ago=timedelta(hours=RECOVERY_HOURS))

    assert by_group(muscle_statuses(log, EXERCISES, now=NOW))[MuscleGroup.CHEST].recovered


def test_secondary_muscles_do_not_need_recovery():
    log = sets('chest-press', 3, ago=timedelta(hours=1))

    triceps = by_group(muscle_statuses(log, EXERCISES, now=NOW))[MuscleGroup.TRICEPS]

    assert triceps.weekly_sets == 1.5
    assert triceps.recovered


def test_unknown_exercises_and_future_sets_are_ignored():
    log = [DoneSet('no-such-exercise', NOW), DoneSet('chest-press', NOW + timedelta(hours=1))]

    assert all(status.weekly_sets == 0 for status in muscle_statuses(log, EXERCISES, now=NOW))

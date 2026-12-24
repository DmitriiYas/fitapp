# Planner specification (draft)

Draft for [KAN-43](https://fitappproject.atlassian.net/browse/KAN-43). Once the team agrees on it,
it moves to Confluence, which is where KAN-43 asks for it. Each rule says where it stands:

- **Prototype**: implemented and unit tested on the `prototype` branch (`backend/app/planner/`).
- **Proposal**: not built yet; a starting point for the team to agree or change.

Values written as **[N]** are still to be agreed under
[KAN-37](https://fitappproject.atlassian.net/browse/KAN-37). Where the prototype uses a value, it
is given as the suggested default.

## Principles

1. **Deterministic.** The same log and settings always give the same workout. No language model.
2. **No decisions in the gym.** The user taps once per set; everything else is prepared.
3. **Conservative.** When in doubt, keep the weight. An exercise new to the user starts light.
4. **Data, not code.** Exercises, equipment, muscles and substitutes live in a catalogue file
   ([KAN-42](https://fitappproject.atlassian.net/browse/KAN-42)).

## Inputs

| Input | Source |
|---|---|
| Exercise catalogue: id, name, equipment, primary and secondary muscles, start weight, weight step, equivalents | Data file |
| Set log: date, exercise, weight, reps | Workout mode |
| Settings: goal, training days, session length, unavailable equipment | Sign-up setup ([KAN-6](https://fitappproject.atlassian.net/browse/KAN-6)) |
| Swaps and "too easy" / "too hard" taps | Workout mode |

Catalogue used in the examples (from the prototype):

| Exercise | Equipment | Primary | Secondary | Start | Step | Substitute |
|---|---|---|---|---|---|---|
| Leg press | machine | quadriceps, glutes | hamstrings | 40 kg | 5 kg | Goblet squat |
| Goblet squat | dumbbell | quadriceps, glutes | abs | 8 kg | 2 kg | Leg press |
| Chest press machine | machine | chest | front delts, triceps | 20 kg | 5 kg | Dumbbell bench press |
| Dumbbell bench press | dumbbell | chest | front delts, triceps | 8 kg | 2 kg | Chest press machine |
| Lat pulldown | cable | lats | biceps, upper back | 25 kg | 5 kg | Seated cable row |
| Seated cable row | cable | upper back, lats | biceps | 25 kg | 5 kg | Lat pulldown |

## 1. Exercise selection

**Prototype:** every workout is the same full-body session: leg press, chest press machine, lat
pulldown.

**Proposal** (with rules 7 and 8): rank the muscle groups that are recovered and furthest below
their weekly volume target. For each of the top groups, pick the catalogue exercise whose primary
muscles include it, skipping exercises whose equipment is unavailable (rule 9). Stop when the
session length is filled: **[N]** exercises per session, suggested 3 to 5.

*Example.* Weekly targets 10 sets per group. Done this week: quadriceps 9, chest 3, lats 6; all
recovered. Max 2 exercises. → chest (7 below), then lats (4 below): chest press machine, lat
pulldown.

## 2. Order

**Prototype:** fixed catalogue order (legs, push, pull).

**Proposal:** exercises training larger muscle groups first (legs, back, chest, then the
rest); ties broken by catalogue order, so the order is always the same.

*Example.* Selected: lat pulldown, leg press, chest press machine. → leg press, lat pulldown,
chest press machine.

## 3. Sets

**Prototype:** 3 working sets per exercise (`SETS_PER_EXERCISE = 3`). **[N]** to confirm.

*Example.* Any planned exercise → 3 sets.

## 4. Reps

**Prototype:** a target of 12 reps per set (`TARGET_REPS = 12`). **[N]** to confirm; the goal
from sign-up could change it later (e.g. lower reps for strength).

*Example.* Any planned exercise → 3 × 12.

## 5. Starting weight

**Prototype:** an exercise with no history starts at its catalogue start weight.

*Example.* Leg press, never logged → 40 kg.

## 6. Progression

**Prototype:** look at the exercise's last session. The working weight is the heaviest weight
logged. If at least 3 sets were done at that weight with 12 reps or more, add one weight step;
otherwise keep the weight. The weight never goes down through this rule.

*Examples.*

| Last session (leg press) | Next weight |
|---|---|
| none | 40 kg (rule 5) |
| 40 × 12, 40 × 12, 40 × 12 | 45 kg |
| 40 × 12, 40 × 12, 40 × 10 | 40 kg |
| 40 × 12, 40 × 12, 35 × 12 | 40 kg (only 2 full sets at the working weight) |
| 45 × 12, 45 × 12, 45 × 12, 45 × 12 | 50 kg |
| 50 × 12, 40 × 12, 40 × 12 | 50 kg (only 1 full set at the working weight; never lower) |

## 7. Weekly volume

**Proposal** ([KAN-44](https://fitappproject.atlassian.net/browse/KAN-44)): for each of the 13
muscle groups, count the sets logged in the last 7 days. A set counts 1 for each primary muscle
and **[N]** (suggested 0.5) for each secondary muscle. Compare with a weekly target of **[N]**
sets per group (suggested 10).

*Example.* Last 7 days: 3 sets of chest press, 3 sets of lat pulldown. → chest 3, front delts
1.5, triceps 1.5, lats 3, biceps 1.5, upper back 1.5; all other groups 0.

## 8. Recovery

**Proposal** ([KAN-44](https://fitappproject.atlassian.net/browse/KAN-44)): a muscle group is
recovered **[N]** hours (suggested 48) after the last session that trained it as a primary
muscle. Groups not recovered are not selected by rule 1.

*Example.* Chest trained Monday 18:00. On Tuesday 18:00 chest is not recovered; on Wednesday
18:00 it is.

## 9. Substitution

**Proposal** ([KAN-9](https://fitappproject.atlassian.net/browse/KAN-9),
[KAN-46](https://fitappproject.atlassian.net/browse/KAN-46)): the catalogue lists at least one
equivalent per exercise (same primary muscle group).

- *One-tap swap in the gym:* replace with the first equivalent; sets and reps stay as planned,
  and the weight comes from the substitute's own history (rules 5 and 6).
- *Unavailable equipment:* an exercise needing it is never planned; its first available
  equivalent is planned instead.
- *Repeated swaps:* if the user swapped an exercise in the last **[N]** (suggested 2) sessions
  where it was planned, plan the substitute instead.

*Examples.* Leg press machine busy, user taps replace → goblet squat, 3 × 12 at 8 kg (no
history). User marked "machine" unavailable → chest press machine is never planned; dumbbell
bench press is.

## 10. Missed session

**Proposal** ([KAN-14](https://fitappproject.atlassian.net/browse/KAN-14)): a missed session adds
no catch-up work; the next session is planned as usual from the log. After a break of more than
**[N]** days (suggested 14) since an exercise was last done, its next weight is reduced by **[N]**
% (suggested 10 %), rounded down to a weight step, but not below the start weight.

*Examples.* Leg press last done 5 days ago at 50 kg, earned no increase → 50 kg. Leg press last
done 20 days ago at 50 kg → 45 kg.

## Related rules (separate issues)

- **Too easy / too hard** ([KAN-45](https://fitappproject.atlassian.net/browse/KAN-45)): a fixed
  rule for the next set and next workout. To specify.
- **Fatigue deload** ([KAN-59](https://fitappproject.atlassian.net/browse/KAN-59)): a lighter week
  when fatigue is high. To specify.

## Open questions

1. All values marked **[N]** (KAN-37).
2. The list of the 13 muscle groups. The prototype catalogue uses 10: abs, biceps, chest, front
   delts, glutes, hamstrings, lats, quadriceps, triceps, upper back.
3. Does the goal from sign-up change sets and reps, or only exercise choice?

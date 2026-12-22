"""Request and response bodies of the JSON API."""

from datetime import UTC, datetime, time
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field

from app.models import SetRating

# NIST SP 800-63B: at least 8 characters; the upper bound keeps hashing cheap to request.
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128

# A time in UTC. The database hands back times in its own time zone, while a row made in this
# request still holds the UTC time it was given; converting keeps both answers the same.
UtcDateTime = Annotated[datetime, AfterValidator(lambda moment: moment.astimezone(UTC))]

# What one set may record. The weight fits the numeric(6, 2) column; no real set has more reps.
WEIGHT_KG_MAX = Decimal('9999.99')
REPS_MAX = 100


class RequestBody(BaseModel):
    """Base of request bodies: an unknown field is an error, not silently dropped."""

    model_config = ConfigDict(extra='forbid')


class RegisterRequest(RequestBody):
    """Sign-up form."""

    email: EmailStr
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)
    # FR-1.5: only people aged 16 or older may register. No birth date is collected or stored.
    confirms_age_16_or_older: Literal[True] = Field(
        description='Must be true: the user confirms being 16 or older.'
    )


class LoginRequest(RequestBody):
    """Login form."""

    email: EmailStr
    password: str = Field(max_length=PASSWORD_MAX_LENGTH)


class UpdateMeRequest(RequestBody):
    """Changes to the logged-in user's own account."""

    email: EmailStr


class UserResponse(BaseModel):
    """An account as the API shows it. Never includes the password hash."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


class TrainingDayResponse(BaseModel):
    """One weekday the user trains on, with the time and the gym."""

    model_config = ConfigDict(from_attributes=True)

    weekday: int = Field(description='1 = Monday ... 7 = Sunday.')
    start_time: time = Field(description="Local time at the user's gym, e.g. 18:00:00.")
    gym: str


class MuscleStatusResponse(BaseModel):
    """One muscle group: weighted sets of the last 7 days against the target, and recovery."""

    model_config = ConfigDict(from_attributes=True)

    group: str
    weekly_sets: float
    target_sets: int
    last_trained_at: datetime | None
    # 0 just after training, 100 once recovered.
    recovery_percent: int
    recovered: bool


class LevelResponse(BaseModel):
    """A level, with the amount it counts and where this and the next level start."""

    model_config = ConfigDict(from_attributes=True)

    level: int
    current: float
    level_start: float
    next_level_start: float


class MuscleStatsResponse(BaseModel):
    """One muscle group's level from all its sets, and its fatigue now."""

    model_config = ConfigDict(from_attributes=True)

    group: str
    total_sets: float
    level: LevelResponse
    # 100 just after training, 0 once recovered.
    fatigue_percent: int


class ExerciseStrengthResponse(BaseModel):
    """The best estimated one-rep max of one exercise."""

    exercise_id: str
    exercise_name: str
    one_rep_max_kg: float


class CharacterResponse(BaseModel):
    """The character's stats, all worked out from the user's log."""

    xp: int
    level: LevelResponse
    muscles: list[MuscleStatsResponse]
    strength: list[ExerciseStrengthResponse]


class RecordSetRequest(RequestBody):
    """One set the user just did, of an exercise of their next workout."""

    client_id: UUID = Field(
        description='Made by the browser for this set; sending the same id again stores nothing.'
    )
    planned_exercise_id: int
    weight_kg: Decimal = Field(ge=0, le=WEIGHT_KG_MAX, decimal_places=2)
    reps: int = Field(ge=0, le=REPS_MAX)
    rating: SetRating | None = Field(
        default=None, description='How the set felt; leave out for a set done as planned.'
    )


class LoggedSetResponse(BaseModel):
    """A stored set."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: UUID
    planned_exercise_id: int | None
    exercise_id: str
    weight_kg: float
    reps: int
    rating: SetRating | None
    performed_at: UtcDateTime


class PlannedExerciseResponse(BaseModel):
    """One exercise of a workout, with the sets already done of it."""

    id: int
    position: int
    exercise_id: str
    exercise_name: str
    sets: int
    target_reps: int
    weight_kg: float
    weight_step_kg: float = Field(description='How much "lower weight" takes off in one tap.')
    explanation: str
    logged_sets: list[LoggedSetResponse]


class WorkoutResponse(BaseModel):
    """A workout with its exercises in order."""

    id: int
    planned_for: UtcDateTime
    status: str
    started_at: UtcDateTime | None
    finished_at: UtcDateTime | None
    exercises: list[PlannedExerciseResponse]


class DoneSetResponse(BaseModel):
    """One set in the summary of a finished workout."""

    exercise_id: str
    exercise_name: str
    weight_kg: float
    reps: int


class WorkoutSummaryResponse(BaseModel):
    """What a finished workout contained."""

    workout_id: int
    started_at: UtcDateTime | None
    finished_at: UtcDateTime
    sets: list[DoneSetResponse]
    set_count: int
    total_kg: float = Field(description='Weight times reps, summed over all sets.')


class ErrorResponse(BaseModel):
    """Body of every 4xx answer raised by our handlers."""

    detail: str

"""Table models. A change here needs a matching migration in `migrations/versions/`."""
import datetime

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class SetLog(Base):
    """One completed set, recorded with one tap in workout mode."""

    __tablename__ = 'set_logs'

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    exercise_id: Mapped[str] = mapped_column(String(64), index=True)
    weight_kg: Mapped[float] = mapped_column(Float)
    reps: Mapped[int] = mapped_column(Integer)
    logged_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class PerformanceRule(Base):
    __tablename__ = "performance_rules"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    rule_name: Mapped[str] = mapped_column(String(100), nullable=False)
    rule_type: Mapped[str] = mapped_column(String(32), nullable=False)
    base_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    delay_penalty: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    rejection_penalty: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    bonus_per_day: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[int | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    score_records = relationship("ScoreRecord", back_populates="rule")

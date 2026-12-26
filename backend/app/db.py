from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, Float, Integer, String, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    pass


class CaseRecord(Base):
    __tablename__ = "cases"

    transaction_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ml_score: Mapped[float] = mapped_column(Float)
    decision: Mapped[str | None] = mapped_column(String, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    decision_rationale: Mapped[str | None] = mapped_column(String, nullable=True)
    report: Mapped[str | None] = mapped_column(String, nullable=True)
    citation_clean: Mapped[bool | None] = mapped_column(nullable=True)
    revision_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    human_decision: Mapped[str | None] = mapped_column(String, nullable=True)
    human_notes: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )


class AuditLogEntry(Base):
    """Append-only karar izi. Hicbir satir guncellenmez/silinmez -- fraud
    operasyonlarinda 'kim ne zaman ne karar verdi' sorusunun denetlenebilir
    cevabi olmasi gerekir."""

    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    transaction_id: Mapped[int] = mapped_column(Integer, index=True)
    event_type: Mapped[str] = mapped_column(String)  # "agent_decision" | "human_decision"
    payload: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


_engine = None
_SessionLocal = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = create_engine(settings.database_url, future=True)
    return _engine


def get_session():
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), expire_on_commit=False, future=True)
    return _SessionLocal()


def init_db():
    Base.metadata.create_all(get_engine())

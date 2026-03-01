from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


class Adoption(Base):
    __tablename__ = "adoptions"
    __table_args__ = (
        Index("ix_adoptions_org_adopted_at", "org_id", "adopted_at"),
        Index("ix_adoptions_case_id", "case_id"),
        Index("ix_adoptions_city_adopted_at", "adoption_city", "adopted_at"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True)
    org_id: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), nullable=False)
    case_id: Mapped[str] = mapped_column(ForeignKey("rescue_cases.id", ondelete="RESTRICT"), nullable=False)
    adopted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    adoption_city: Mapped[str] = mapped_column(String(120), nullable=False)
    adoption_state: Mapped[str] = mapped_column(String(120), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AdoptionFollowup(Base):
    __tablename__ = "adoption_followups"
    __table_args__ = (Index("ix_adoption_followups_adoption_id", "adoption_id"),)

    id: Mapped[str] = mapped_column(String, primary_key=True)
    adoption_id: Mapped[str] = mapped_column(ForeignKey("adoptions.id", ondelete="CASCADE"), nullable=False)
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(64), nullable=False)
    notes_private: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

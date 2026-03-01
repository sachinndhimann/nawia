import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.adoption import Adoption, AdoptionFollowup


def create_adoption(
    db: Session,
    org_id: str,
    case_id: str,
    adopted_at: datetime,
    adoption_city: str,
    adoption_state: str,
    adoption_id: str | None = None,
) -> Adoption:
    adoption = Adoption(
        id=adoption_id or f"adp_{uuid.uuid4().hex}",
        org_id=org_id,
        case_id=case_id,
        adopted_at=adopted_at,
        adoption_city=adoption_city,
        adoption_state=adoption_state,
    )
    db.add(adoption)
    db.commit()
    db.refresh(adoption)
    return adoption


def create_adoption_followup(
    db: Session,
    adoption_id: str,
    at: datetime,
    status: str,
    notes_private: str | None,
    followup_id: str | None = None,
) -> AdoptionFollowup:
    followup = AdoptionFollowup(
        id=followup_id or f"af_{uuid.uuid4().hex}",
        adoption_id=adoption_id,
        at=at,
        status=status,
        notes_private=notes_private,
    )
    db.add(followup)
    db.commit()
    db.refresh(followup)
    return followup


def get_adoption(db: Session, adoption_id: str) -> Adoption | None:
    return db.scalar(select(Adoption).where(Adoption.id == adoption_id))

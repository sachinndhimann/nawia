import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.rescue_case import RescueCase


def create_rescue_case(
    db: Session,
    org_id: str,
    reported_at: datetime,
    source: str,
    species: str,
    sex: str | None,
    estimated_age_months: int | None,
    zone_id: str,
    severity: str,
    status: str,
    injury_types: list[str],
    notes_private: str | None,
    case_id: str | None = None,
) -> RescueCase:
    case = RescueCase(
        id=case_id or f"case_{uuid.uuid4().hex}",
        org_id=org_id,
        reported_at=reported_at,
        source=source,
        species=species,
        sex=sex,
        estimated_age_months=estimated_age_months,
        zone_id=zone_id,
        severity=severity,
        status=status,
        injury_types=injury_types,
        notes_private=notes_private,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return case


def list_rescue_cases(
    db: Session,
    org_id: str,
    from_dt: datetime | None = None,
    to_dt: datetime | None = None,
    zone_id: str | None = None,
    severity: str | None = None,
) -> list[RescueCase]:
    query = select(RescueCase).where(RescueCase.org_id == org_id)
    if from_dt:
        query = query.where(RescueCase.reported_at >= from_dt)
    if to_dt:
        query = query.where(RescueCase.reported_at <= to_dt)
    if zone_id:
        query = query.where(RescueCase.zone_id == zone_id)
    if severity:
        query = query.where(RescueCase.severity == severity)
    query = query.order_by(RescueCase.reported_at.desc())
    return list(db.scalars(query).all())


def get_case(db: Session, case_id: str) -> RescueCase | None:
    return db.scalar(select(RescueCase).where(RescueCase.id == case_id))

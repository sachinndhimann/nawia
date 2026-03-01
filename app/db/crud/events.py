import uuid
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.event import Event


def create_event(
    db: Session,
    org_id: str,
    event_type: str,
    event_date: date,
    city: str,
    state: str,
    zone_id: str,
    counts: dict,
    event_metadata: dict,
    notes_private: str | None,
    event_id: str | None = None,
) -> Event:
    event = Event(
        id=event_id or f"evt_{uuid.uuid4().hex}",
        org_id=org_id,
        event_type=event_type,
        event_date=event_date,
        city=city,
        state=state,
        zone_id=zone_id,
        counts=counts,
        event_metadata=event_metadata,
        notes_private=notes_private,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_events(
    db: Session,
    org_id: str,
    from_date: date | None = None,
    to_date: date | None = None,
    event_type: str | None = None,
    zone_id: str | None = None,
) -> list[Event]:
    query = select(Event).where(Event.org_id == org_id)
    if from_date:
        query = query.where(Event.event_date >= from_date)
    if to_date:
        query = query.where(Event.event_date <= to_date)
    if event_type:
        query = query.where(Event.event_type == event_type)
    if zone_id:
        query = query.where(Event.zone_id == zone_id)
    query = query.order_by(Event.event_date.desc())
    return list(db.scalars(query).all())

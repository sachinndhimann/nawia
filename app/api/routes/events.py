from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.deps import RequestActor, get_db, get_org_or_admin_actor
from app.core.metrics import EVENTS_CREATED
from app.db.crud.events import create_event, list_events
from app.db.crud.zones import get_zone

router = APIRouter(prefix="/v1", tags=["events"])


class EventCreateRequest(BaseModel):
    event_type: str = Field(min_length=2, max_length=64)
    event_date: date
    city: str = Field(min_length=2, max_length=120)
    state: str = Field(min_length=2, max_length=120)
    zone_id: str
    counts: dict = Field(default_factory=dict)
    metadata: dict = Field(default_factory=dict)
    notes_private: str | None = None


class EventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: str
    org_id: str
    event_type: str
    event_date: date
    city: str
    state: str
    zone_id: str
    counts: dict
    metadata: dict = Field(validation_alias="event_metadata", serialization_alias="metadata")
    notes_private: str | None
    created_at: datetime


@router.post("/orgs/{org_id}/events", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event_endpoint(
    org_id: str,
    payload: EventCreateRequest,
    db: Session = Depends(get_db),
    actor: RequestActor = Depends(get_org_or_admin_actor),
) -> EventResponse:
    actor.ensure_org_access(org_id)

    zone = get_zone(db, payload.zone_id)
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")

    event = create_event(
        db,
        org_id=org_id,
        event_type=payload.event_type,
        event_date=payload.event_date,
        city=payload.city,
        state=payload.state,
        zone_id=payload.zone_id,
        counts=payload.counts,
        event_metadata=payload.metadata,
        notes_private=payload.notes_private,
    )
    EVENTS_CREATED.inc()
    return EventResponse.model_validate(event)


@router.get("/orgs/{org_id}/events", response_model=list[EventResponse])
def list_events_endpoint(
    org_id: str,
    from_: date | None = Query(default=None, alias="from"),
    to: date | None = Query(default=None),
    event_type: str | None = Query(default=None),
    zone_id: str | None = Query(default=None),
    db: Session = Depends(get_db),
    actor: RequestActor = Depends(get_org_or_admin_actor),
) -> list[EventResponse]:
    actor.ensure_org_access(org_id)

    events = list_events(
        db,
        org_id=org_id,
        from_date=from_,
        to_date=to,
        event_type=event_type,
        zone_id=zone_id,
    )
    return [EventResponse.model_validate(event) for event in events]

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.deps import RequestActor, get_db, get_org_or_admin_actor
from app.core.metrics import RESCUE_CASES_CREATED
from app.db.crud.rescue_cases import create_rescue_case, list_rescue_cases
from app.db.crud.zones import get_zone

router = APIRouter(prefix="/v1", tags=["rescue-cases"])


class RescueCaseCreateRequest(BaseModel):
    reported_at: datetime
    source: str = Field(min_length=2, max_length=120)
    species: str = Field(min_length=2, max_length=120)
    sex: str | None = None
    estimated_age_months: int | None = None
    zone_id: str
    severity: str = Field(min_length=2, max_length=32)
    status: str = Field(min_length=2, max_length=64)
    injury_types: list[str] = Field(default_factory=list)
    notes_private: str | None = None


class RescueCaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    org_id: str
    reported_at: datetime
    source: str
    species: str
    sex: str | None
    estimated_age_months: int | None
    zone_id: str
    severity: str
    status: str
    injury_types: list[str]
    notes_private: str | None
    created_at: datetime
    updated_at: datetime


@router.post(
    "/orgs/{org_id}/rescue-cases",
    response_model=RescueCaseResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_rescue_case_endpoint(
    org_id: str,
    payload: RescueCaseCreateRequest,
    db: Session = Depends(get_db),
    actor: RequestActor = Depends(get_org_or_admin_actor),
) -> RescueCaseResponse:
    actor.ensure_org_access(org_id)

    zone = get_zone(db, payload.zone_id)
    if not zone:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")

    case = create_rescue_case(
        db,
        org_id=org_id,
        reported_at=payload.reported_at,
        source=payload.source,
        species=payload.species,
        sex=payload.sex,
        estimated_age_months=payload.estimated_age_months,
        zone_id=payload.zone_id,
        severity=payload.severity,
        status=payload.status,
        injury_types=payload.injury_types,
        notes_private=payload.notes_private,
    )
    RESCUE_CASES_CREATED.inc()
    return RescueCaseResponse.model_validate(case)


@router.get("/orgs/{org_id}/rescue-cases", response_model=list[RescueCaseResponse])
def list_rescue_cases_endpoint(
    org_id: str,
    from_: datetime | None = Query(default=None, alias="from"),
    to: datetime | None = Query(default=None),
    zone_id: str | None = Query(default=None),
    severity: str | None = Query(default=None),
    db: Session = Depends(get_db),
    actor: RequestActor = Depends(get_org_or_admin_actor),
) -> list[RescueCaseResponse]:
    actor.ensure_org_access(org_id)

    cases = list_rescue_cases(
        db,
        org_id=org_id,
        from_dt=from_,
        to_dt=to,
        zone_id=zone_id,
        severity=severity,
    )
    return [RescueCaseResponse.model_validate(item) for item in cases]

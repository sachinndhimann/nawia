from datetime import datetime

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.deps import RequestActor, get_db, get_org_or_admin_actor
from app.db.crud.zones import create_zone, list_zones

router = APIRouter(prefix="/v1", tags=["zones"])


class ZoneCreateRequest(BaseModel):
    city: str = Field(min_length=2, max_length=120)
    state: str = Field(min_length=2, max_length=120)
    name: str = Field(min_length=2, max_length=120)
    centroid_lat: float
    centroid_lng: float
    privacy_level: str = "standard"


class ZoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    city: str
    state: str
    name: str
    centroid_lat: float
    centroid_lng: float
    privacy_level: str
    created_at: datetime


@router.post("/zones", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone_endpoint(
    payload: ZoneCreateRequest,
    db: Session = Depends(get_db),
    _actor: RequestActor = Depends(get_org_or_admin_actor),
) -> ZoneResponse:
    zone = create_zone(
        db,
        city=payload.city,
        state=payload.state,
        name=payload.name,
        centroid_lat=payload.centroid_lat,
        centroid_lng=payload.centroid_lng,
        privacy_level=payload.privacy_level,
    )
    return ZoneResponse.model_validate(zone)


@router.get("/zones", response_model=list[ZoneResponse])
def list_zones_endpoint(
    city: str | None = Query(default=None),
    state: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _actor: RequestActor = Depends(get_org_or_admin_actor),
) -> list[ZoneResponse]:
    return [ZoneResponse.model_validate(z) for z in list_zones(db, city=city, state=state)]

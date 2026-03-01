import hashlib
import json
from datetime import date

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.core.config import get_settings
from app.services.aggregation import get_city_overview, get_city_zone_metrics, get_zone_daily_timeseries

router = APIRouter(prefix="/v1/public", tags=["public"])
settings = get_settings()


class CityOverviewResponse(BaseModel):
    city: str
    from_date: date
    to_date: date
    rescue_count: int
    critical_cases_count: int
    sterilizations_total: int
    rabies_vaccinations_total: int
    adoptions_total: int
    deceased_total: int


class ZoneAggregateResponse(BaseModel):
    zone_id: str
    zone_name: str
    rescue_count: int
    critical_cases_count: int
    sterilizations_total: int
    rabies_vaccinations_total: int
    adoptions_total: int
    deceased_total: int


class DailyZoneResponse(BaseModel):
    date: date
    rescues: int
    sterilizations: int
    vaccinations: int


def _apply_public_cache(response: Response, payload: dict | list, if_none_match: str | None) -> Response | None:
    serialized = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    etag = hashlib.sha256(serialized).hexdigest()
    response.headers["Cache-Control"] = f"public, max-age={settings.public_cache_seconds}"
    response.headers["ETag"] = etag
    if if_none_match == etag:
        return Response(status_code=status.HTTP_304_NOT_MODIFIED)
    return None


@router.get("/cities/{city}/overview", response_model=CityOverviewResponse)
def city_overview(
    city: str,
    response: Response,
    from_: date = Query(alias="from"),
    to: date = Query(),
    if_none_match: str | None = Header(default=None, alias="If-None-Match"),
    db: Session = Depends(get_db),
) -> CityOverviewResponse:
    if from_ > to:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="from must be <= to")

    result = get_city_overview(db, city=city, from_date=from_, to_date=to)
    payload = {
        "city": city,
        "from_date": from_,
        "to_date": to,
        **result,
    }

    cache_response = _apply_public_cache(response, payload, if_none_match)
    if cache_response:
        return cache_response

    return CityOverviewResponse.model_validate(payload)


@router.get("/cities/{city}/zones", response_model=list[ZoneAggregateResponse])
def city_zones(
    city: str,
    response: Response,
    from_: date = Query(alias="from"),
    to: date = Query(),
    if_none_match: str | None = Header(default=None, alias="If-None-Match"),
    db: Session = Depends(get_db),
) -> list[ZoneAggregateResponse]:
    if from_ > to:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="from must be <= to")

    rows = get_city_zone_metrics(db, city=city, from_date=from_, to_date=to)
    cache_response = _apply_public_cache(response, rows, if_none_match)
    if cache_response:
        return cache_response

    return [ZoneAggregateResponse.model_validate(row) for row in rows]


@router.get("/zones/{zone_id}/daily", response_model=list[DailyZoneResponse])
def zone_daily(
    zone_id: str,
    response: Response,
    from_: date = Query(alias="from"),
    to: date = Query(),
    if_none_match: str | None = Header(default=None, alias="If-None-Match"),
    db: Session = Depends(get_db),
) -> list[DailyZoneResponse]:
    if from_ > to:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="from must be <= to")

    rows = get_zone_daily_timeseries(db, zone_id=zone_id, from_date=from_, to_date=to)
    cache_response = _apply_public_cache(response, rows, if_none_match)
    if cache_response:
        return cache_response

    return [DailyZoneResponse.model_validate(row) for row in rows]

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.zone import Zone


def create_zone(
    db: Session,
    city: str,
    state: str,
    name: str,
    centroid_lat: float,
    centroid_lng: float,
    privacy_level: str = "standard",
    zone_id: str | None = None,
) -> Zone:
    zone = Zone(
        id=zone_id or f"zone_{uuid.uuid4().hex}",
        city=city,
        state=state,
        name=name,
        centroid_lat=centroid_lat,
        centroid_lng=centroid_lng,
        privacy_level=privacy_level,
    )
    db.add(zone)
    db.commit()
    db.refresh(zone)
    return zone


def list_zones(db: Session, city: str | None = None, state: str | None = None) -> list[Zone]:
    query = select(Zone)
    if city:
        query = query.where(Zone.city == city)
    if state:
        query = query.where(Zone.state == state)
    query = query.order_by(Zone.city.asc(), Zone.name.asc())
    return list(db.scalars(query).all())


def get_zone(db: Session, zone_id: str) -> Zone | None:
    return db.scalar(select(Zone).where(Zone.id == zone_id))

import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.org import Org, OrgAPIKey


def create_org(db: Session, name: str, city: str, state: str, org_id: str | None = None) -> Org:
    org = Org(id=org_id or f"org_{uuid.uuid4().hex}", name=name, city=city, state=state)
    db.add(org)
    db.commit()
    db.refresh(org)
    return org


def get_org(db: Session, org_id: str) -> Org | None:
    return db.scalar(select(Org).where(Org.id == org_id))


def create_org_api_key(
    db: Session,
    org_id: str,
    key_hash: str,
    label: str,
    key_id: str | None = None,
) -> OrgAPIKey:
    api_key = OrgAPIKey(
        id=key_id or f"key_{uuid.uuid4().hex}",
        org_id=org_id,
        key_hash=key_hash,
        label=label,
        is_active=True,
    )
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key


def get_active_api_key_by_hash(db: Session, key_hash: str) -> OrgAPIKey | None:
    return db.scalar(
        select(OrgAPIKey).where(
            OrgAPIKey.key_hash == key_hash,
            OrgAPIKey.is_active.is_(True),
        )
    )


def touch_api_key(db: Session, api_key: OrgAPIKey, at: datetime) -> None:
    api_key.last_used_at = at
    db.add(api_key)
    db.commit()

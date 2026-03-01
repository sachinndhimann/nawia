from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import constant_time_compare, hash_api_key, utcnow
from app.db.crud.orgs import get_active_api_key_by_hash, get_org, touch_api_key
from app.db.models.org import Org
from app.db.session import get_db_session

settings = get_settings()


@dataclass
class RequestActor:
    is_admin: bool
    org: Org | None = None

    def ensure_org_access(self, org_id: str) -> None:
        if self.is_admin:
            return
        if not self.org or self.org.id != org_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden org scope")


def get_db(db: Session = Depends(get_db_session)) -> Session:
    return db


def _validate_api_key(db: Session, raw_key: str) -> Org:
    hashed = hash_api_key(raw_key, settings.api_key_pepper)
    key_record = get_active_api_key_by_hash(db, hashed)
    if not key_record:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

    if not constant_time_compare(key_record.key_hash, hashed):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")

    org = get_org(db, key_record.org_id)
    if not org:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key org")

    touch_api_key(db, key_record, utcnow())
    return org


def get_admin_actor(x_admin_token: str = Header(..., alias="X-Admin-Token")) -> RequestActor:
    if not constant_time_compare(x_admin_token, settings.admin_token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin token")
    return RequestActor(is_admin=True, org=None)


def get_org_actor(
    db: Session = Depends(get_db),
    x_api_key: str = Header(..., alias="X-API-Key"),
) -> RequestActor:
    org = _validate_api_key(db, x_api_key)
    return RequestActor(is_admin=False, org=org)


def get_org_or_admin_actor(
    db: Session = Depends(get_db),
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
    x_admin_token: str | None = Header(default=None, alias="X-Admin-Token"),
) -> RequestActor:
    if x_admin_token and constant_time_compare(x_admin_token, settings.admin_token):
        return RequestActor(is_admin=True, org=None)

    if x_api_key:
        org = _validate_api_key(db, x_api_key)
        return RequestActor(is_admin=False, org=org)

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing credentials")

from pydantic import BaseModel, ConfigDict, Field


class CreateOrgRequest(BaseModel):
    name: str = Field(min_length=2, max_length=255)
    city: str = Field(min_length=2, max_length=120)
    state: str = Field(min_length=2, max_length=120)


class OrgResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    city: str
    state: str


class CreateAPIKeyRequest(BaseModel):
    label: str = Field(min_length=2, max_length=255)


class APIKeyResponse(BaseModel):
    id: str
    org_id: str
    label: str
    api_key: str


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_admin_actor, get_db
from app.core.config import get_settings
from app.core.security import generate_api_key, hash_api_key
from app.db.crud.orgs import create_org, create_org_api_key, get_org

router = APIRouter(prefix="/v1", tags=["orgs"])
settings = get_settings()


@router.post("/orgs", response_model=OrgResponse, status_code=status.HTTP_201_CREATED)
def create_org_endpoint(
    payload: CreateOrgRequest,
    db: Session = Depends(get_db),
    _admin=Depends(get_admin_actor),
) -> OrgResponse:
    org = create_org(db, name=payload.name, city=payload.city, state=payload.state)
    return OrgResponse.model_validate(org)


@router.post(
    "/orgs/{org_id}/api-keys",
    response_model=APIKeyResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_org_api_key_endpoint(
    org_id: str,
    payload: CreateAPIKeyRequest,
    db: Session = Depends(get_db),
    _admin=Depends(get_admin_actor),
) -> APIKeyResponse:
    org = get_org(db, org_id)
    if not org:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Org not found")

    raw_key = generate_api_key(prefix="nawia")
    key_hash = hash_api_key(raw_key, settings.api_key_pepper)
    key = create_org_api_key(db, org_id=org_id, key_hash=key_hash, label=payload.label)
    return APIKeyResponse(id=key.id, org_id=key.org_id, label=key.label, api_key=raw_key)

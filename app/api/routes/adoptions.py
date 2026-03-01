from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.deps import RequestActor, get_db, get_org_or_admin_actor
from app.core.metrics import ADOPTIONS_CREATED
from app.db.crud.adoptions import create_adoption, create_adoption_followup, get_adoption
from app.db.crud.rescue_cases import get_case

router = APIRouter(prefix="/v1", tags=["adoptions"])


class AdoptionCreateRequest(BaseModel):
    case_id: str
    adopted_at: datetime
    adoption_city: str = Field(min_length=2, max_length=120)
    adoption_state: str = Field(min_length=2, max_length=120)


class AdoptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    org_id: str
    case_id: str
    adopted_at: datetime
    adoption_city: str
    adoption_state: str
    created_at: datetime


class FollowupCreateRequest(BaseModel):
    at: datetime
    status: str = Field(min_length=2, max_length=64)
    notes_private: str | None = None


class FollowupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    adoption_id: str
    at: datetime
    status: str
    notes_private: str | None
    created_at: datetime


@router.post("/orgs/{org_id}/adoptions", response_model=AdoptionResponse, status_code=status.HTTP_201_CREATED)
def create_adoption_endpoint(
    org_id: str,
    payload: AdoptionCreateRequest,
    db: Session = Depends(get_db),
    actor: RequestActor = Depends(get_org_or_admin_actor),
) -> AdoptionResponse:
    actor.ensure_org_access(org_id)

    case = get_case(db, payload.case_id)
    if not case or case.org_id != org_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found for org")

    adoption = create_adoption(
        db,
        org_id=org_id,
        case_id=payload.case_id,
        adopted_at=payload.adopted_at,
        adoption_city=payload.adoption_city,
        adoption_state=payload.adoption_state,
    )
    ADOPTIONS_CREATED.inc()
    return AdoptionResponse.model_validate(adoption)


@router.post(
    "/adoptions/{adoption_id}/followups",
    response_model=FollowupResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_followup_endpoint(
    adoption_id: str,
    payload: FollowupCreateRequest,
    db: Session = Depends(get_db),
    actor: RequestActor = Depends(get_org_or_admin_actor),
) -> FollowupResponse:
    adoption = get_adoption(db, adoption_id)
    if not adoption:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Adoption not found")

    actor.ensure_org_access(adoption.org_id)

    followup = create_adoption_followup(
        db,
        adoption_id=adoption_id,
        at=payload.at,
        status=payload.status,
        notes_private=payload.notes_private,
    )
    return FollowupResponse.model_validate(followup)

from datetime import datetime, timezone

from fastapi import APIRouter, Header, HTTPException, Response, status

from app.core.config import get_settings
from app.core.metrics import render_metrics

settings = get_settings()
router = APIRouter(tags=["health"])


@router.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


@router.get("/metrics")
def metrics(x_metrics_token: str | None = Header(default=None, alias="X-Metrics-Token")) -> Response:
    if settings.metrics_auth_token and x_metrics_token != settings.metrics_auth_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized metrics access")

    body, content_type = render_metrics()
    return Response(content=body, media_type=content_type)

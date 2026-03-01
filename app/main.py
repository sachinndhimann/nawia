import logging
import time
import uuid

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import adoptions, events, health, orgs, public, rescue_cases, zones
from app.core.config import get_settings
from app.core.logging import configure_logging, request_id_ctx
from app.core.metrics import REQUEST_COUNT, REQUEST_ERRORS, REQUEST_LATENCY

settings = get_settings()
configure_logging(settings.log_level)
logger = logging.getLogger("nawia.app")

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="National Animal Welfare Intelligence API (NAWIA)",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_context_and_metrics(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    token = request_id_ctx.set(request_id)
    start = time.perf_counter()

    try:
        response = await call_next(request)
        status_code = response.status_code
    except Exception:
        route_path = request.url.path
        duration = time.perf_counter() - start
        REQUEST_COUNT.labels(route=route_path, method=request.method, status="500").inc()
        REQUEST_LATENCY.labels(route=route_path, method=request.method).observe(duration)
        REQUEST_ERRORS.labels(route=route_path, method=request.method, status="500").inc()
        logger.exception("Unhandled error")
        raise
    finally:
        request_id_ctx.reset(token)

    route = request.scope.get("route")
    route_path = getattr(route, "path", request.url.path)
    duration = time.perf_counter() - start

    REQUEST_COUNT.labels(route=route_path, method=request.method, status=str(status_code)).inc()
    REQUEST_LATENCY.labels(route=route_path, method=request.method).observe(duration)
    if status_code >= 400:
        REQUEST_ERRORS.labels(route=route_path, method=request.method, status=str(status_code)).inc()

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=()"
    if settings.is_production:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start = time.perf_counter()
    response: Response = await call_next(request)
    response.headers["X-Process-Time"] = f"{(time.perf_counter() - start):.6f}"
    return response


app.include_router(health.router)
app.include_router(orgs.router)
app.include_router(zones.router)
app.include_router(rescue_cases.router)
app.include_router(events.router)
app.include_router(adoptions.router)
app.include_router(public.router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": settings.app_name, "docs": "/docs", "health": "/healthz"}

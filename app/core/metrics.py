from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["route", "method", "status"],
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["route", "method"],
    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 5, 10),
)

REQUEST_ERRORS = Counter(
    "http_request_errors_total",
    "HTTP requests that returned errors",
    ["route", "method", "status"],
)

RESCUE_CASES_CREATED = Counter(
    "rescue_cases_created_total",
    "Total rescue cases created",
)

EVENTS_CREATED = Counter(
    "events_created_total",
    "Total events created",
)

ADOPTIONS_CREATED = Counter(
    "adoptions_created_total",
    "Total adoptions created",
)


def render_metrics() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST

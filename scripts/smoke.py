import datetime as dt
import os

import httpx

BASE_URL = os.getenv("SMOKE_BASE_URL", "http://nginx")


def assert_status(resp: httpx.Response, expected: int) -> None:
    if resp.status_code != expected:
        raise RuntimeError(f"Expected {expected}, got {resp.status_code}: {resp.text}")


def main() -> None:
    today = dt.date.today()
    from_date = today - dt.timedelta(days=30)

    with httpx.Client(timeout=20.0) as client:
        health = client.get(f"{BASE_URL}/healthz")
        assert_status(health, 200)

        overview = client.get(
            f"{BASE_URL}/v1/public/cities/Dharamshala/overview",
            params={"from": from_date.isoformat(), "to": today.isoformat()},
        )
        assert_status(overview, 200)
        payload = overview.json()
        required_keys = {
            "rescue_count",
            "critical_cases_count",
            "sterilizations_total",
            "rabies_vaccinations_total",
            "adoptions_total",
            "deceased_total",
        }
        missing = required_keys - set(payload.keys())
        if missing:
            raise RuntimeError(f"Overview response missing keys: {sorted(missing)}")

        metrics = client.get(f"{BASE_URL}/metrics")
        assert_status(metrics, 200)
        if "http_requests_total" not in metrics.text:
            raise RuntimeError("Prometheus metric http_requests_total not found in /metrics")

    print("Smoke checks passed")


if __name__ == "__main__":
    main()

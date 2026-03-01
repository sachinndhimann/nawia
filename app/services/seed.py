import logging
import random
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import delete, select

from app.core.config import get_settings
from app.core.security import hash_api_key
from app.db.crud.orgs import create_org, create_org_api_key, get_org
from app.db.crud.zones import create_zone, get_zone
from app.db.models.adoption import Adoption, AdoptionFollowup
from app.db.models.event import Event
from app.db.models.org import OrgAPIKey
from app.db.models.rescue_case import CaseMedia, RescueCase
from app.db.session import SessionLocal

logger = logging.getLogger("nawia.seed")

PEEPAL_ORG_ID = "org_peepal_farm"
PEEPAL_DEV_KEY = "peepal-farm-dev-key"

ZONE_FIXTURES = [
    {
        "id": "zone_dharamshala_central",
        "name": "Dharamshala Central",
        "city": "Dharamshala",
        "state": "Himachal Pradesh",
        "lat": 32.2190,
        "lng": 76.3234,
        "privacy_level": "standard",
    },
    {
        "id": "zone_mcleod_ganj",
        "name": "McLeod Ganj",
        "city": "Dharamshala",
        "state": "Himachal Pradesh",
        "lat": 32.2426,
        "lng": 76.3213,
        "privacy_level": "high",
    },
    {
        "id": "zone_naddi",
        "name": "Naddi",
        "city": "Dharamshala",
        "state": "Himachal Pradesh",
        "lat": 32.2555,
        "lng": 76.3321,
        "privacy_level": "high",
    },
    {
        "id": "zone_dharamkot",
        "name": "Dharamkot",
        "city": "Dharamshala",
        "state": "Himachal Pradesh",
        "lat": 32.2502,
        "lng": 76.3327,
        "privacy_level": "high",
    },
]


def _ensure_org_and_key() -> None:
    settings = get_settings()

    with SessionLocal() as db:
        org = get_org(db, PEEPAL_ORG_ID)
        if not org:
            org = create_org(
                db,
                org_id=PEEPAL_ORG_ID,
                name="Peepal Farm",
                city="Dharamshala",
                state="Himachal Pradesh",
            )
            logger.info("Created org %s", org.id)

        expected_hash = hash_api_key(PEEPAL_DEV_KEY, settings.api_key_pepper)
        existing = db.scalar(
            select(OrgAPIKey).where(
                OrgAPIKey.org_id == PEEPAL_ORG_ID,
                OrgAPIKey.key_hash == expected_hash,
                OrgAPIKey.is_active.is_(True),
            )
        )
        if not existing:
            create_org_api_key(
                db,
                org_id=PEEPAL_ORG_ID,
                key_hash=expected_hash,
                label="seed-dev-key",
                key_id="key_seed_peepal",
            )
            logger.info("Created seed API key for %s", PEEPAL_ORG_ID)


def _ensure_zones() -> list[str]:
    zone_ids: list[str] = []
    with SessionLocal() as db:
        for fixture in ZONE_FIXTURES:
            zone = get_zone(db, fixture["id"])
            if not zone:
                create_zone(
                    db,
                    zone_id=fixture["id"],
                    city=fixture["city"],
                    state=fixture["state"],
                    name=fixture["name"],
                    centroid_lat=fixture["lat"],
                    centroid_lng=fixture["lng"],
                    privacy_level=fixture["privacy_level"],
                )
            zone_ids.append(fixture["id"])
    return zone_ids


def _clear_org_data(org_id: str) -> None:
    with SessionLocal() as db:
        db.execute(delete(AdoptionFollowup).where(AdoptionFollowup.adoption_id.in_(select(Adoption.id).where(Adoption.org_id == org_id))))
        db.execute(delete(Adoption).where(Adoption.org_id == org_id))
        db.execute(delete(CaseMedia).where(CaseMedia.case_id.in_(select(RescueCase.id).where(RescueCase.org_id == org_id))))
        db.execute(delete(RescueCase).where(RescueCase.org_id == org_id))
        db.execute(delete(Event).where(Event.org_id == org_id))
        db.commit()


def _random_report_time(day: date, rng: random.Random) -> datetime:
    return datetime.combine(day, time(hour=rng.randint(7, 20), minute=rng.randint(0, 59), second=0), tzinfo=timezone.utc)


def seed(days: int = 30) -> None:
    rng = random.Random(42)
    _ensure_org_and_key()
    zone_ids = _ensure_zones()
    _clear_org_data(PEEPAL_ORG_ID)

    today = datetime.now(timezone.utc).date()
    start_day = today - timedelta(days=days - 1)

    case_ids_by_day: dict[date, list[str]] = {}

    with SessionLocal() as db:
        for offset in range(days):
            day = start_day + timedelta(days=offset)
            day_case_ids: list[str] = []

            for zone_id in zone_ids:
                rescues_today = rng.randint(1, 4)
                for _ in range(rescues_today):
                    case_id = f"case_seed_{day.isoformat().replace('-', '')}_{rng.randint(1000, 9999)}"
                    severity = rng.choices(["low", "medium", "high", "critical"], weights=[0.35, 0.35, 0.2, 0.1], k=1)[0]
                    status = rng.choices(["open", "treated", "adopted", "deceased"], weights=[0.45, 0.35, 0.15, 0.05], k=1)[0]
                    db.add(
                        RescueCase(
                            id=case_id,
                            org_id=PEEPAL_ORG_ID,
                            reported_at=_random_report_time(day, rng),
                            source=rng.choice(["helpline", "street-volunteer", "municipal"]),
                            species="dog",
                            sex=rng.choice(["male", "female"]),
                            estimated_age_months=rng.randint(3, 96),
                            zone_id=zone_id,
                            severity=severity,
                            status=status,
                            injury_types=rng.sample(["wound", "fracture", "skin", "infection"], k=rng.randint(0, 2)),
                            notes_private="Seed data - private clinical notes",
                        )
                    )
                    day_case_ids.append(case_id)

                db.add(
                    Event(
                        id=f"evt_seed_{day.isoformat().replace('-', '')}_{zone_id}",
                        org_id=PEEPAL_ORG_ID,
                        event_type="daily_ops",
                        event_date=day,
                        city="Dharamshala",
                        state="Himachal Pradesh",
                        zone_id=zone_id,
                        counts={
                            "sterilizations": rng.randint(0, 5),
                            "rabies_vaccinations": rng.randint(1, 8),
                            "deceased": rng.randint(0, 1),
                        },
                        event_metadata={"team": rng.choice(["A", "B", "C"])},
                        notes_private="Seed event private note",
                    )
                )

            case_ids_by_day[day] = day_case_ids

            adoption_candidates = rng.sample(day_case_ids, k=min(len(day_case_ids), rng.randint(1, 3)))
            for case_id in adoption_candidates:
                adoption_id = f"adp_seed_{day.isoformat().replace('-', '')}_{rng.randint(100, 999)}"
                adopted_at = datetime.combine(day, time(hour=rng.randint(10, 18), minute=rng.randint(0, 59)), tzinfo=timezone.utc)
                db.add(
                    Adoption(
                        id=adoption_id,
                        org_id=PEEPAL_ORG_ID,
                        case_id=case_id,
                        adopted_at=adopted_at,
                        adoption_city="Dharamshala",
                        adoption_state="Himachal Pradesh",
                    )
                )
                if rng.random() > 0.5:
                    db.add(
                        AdoptionFollowup(
                            id=f"af_seed_{rng.randint(10000, 99999)}",
                            adoption_id=adoption_id,
                            at=adopted_at + timedelta(days=rng.randint(2, 10)),
                            status=rng.choice(["stable", "needs-check", "excellent"]),
                            notes_private="Seed follow-up note",
                        )
                    )

        db.commit()

    logger.info("Seeded %s days of data for org=%s city=Dharamshala zones=%s", days, PEEPAL_ORG_ID, len(zone_ids))
    print("Seed complete")
    print(f"Org ID: {PEEPAL_ORG_ID}")
    print(f"API Key (local seed): {PEEPAL_DEV_KEY}")
    print(f"Date Range: {start_day.isoformat()} to {today.isoformat()}")


if __name__ == "__main__":
    seed(days=30)

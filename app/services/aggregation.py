from datetime import date

from sqlalchemy import text
from sqlalchemy.orm import Session


def _safe_int(value: int | None) -> int:
    return int(value or 0)


def get_city_overview(db: Session, city: str, from_date: date, to_date: date) -> dict[str, int]:
    query = text(
        """
        WITH rescue AS (
            SELECT
              COUNT(*)::int AS rescue_count,
              COUNT(*) FILTER (WHERE rc.severity = 'critical')::int AS critical_cases_count
            FROM rescue_cases rc
            JOIN zones z ON z.id = rc.zone_id
            WHERE lower(z.city) = lower(:city)
              AND rc.reported_at::date BETWEEN :from_date AND :to_date
        ),
        events_agg AS (
            SELECT
              COALESCE(SUM((counts->>'sterilizations')::int), 0)::int AS sterilizations_total,
              COALESCE(SUM((counts->>'rabies_vaccinations')::int), 0)::int AS rabies_vaccinations_total,
              COALESCE(SUM((counts->>'deceased')::int), 0)::int AS deceased_total
            FROM events
            WHERE lower(city) = lower(:city)
              AND event_date BETWEEN :from_date AND :to_date
        ),
        adoptions_agg AS (
            SELECT COUNT(*)::int AS adoptions_total
            FROM adoptions
            WHERE lower(adoption_city) = lower(:city)
              AND adopted_at::date BETWEEN :from_date AND :to_date
        )
        SELECT
          rescue.rescue_count,
          rescue.critical_cases_count,
          events_agg.sterilizations_total,
          events_agg.rabies_vaccinations_total,
          adoptions_agg.adoptions_total,
          events_agg.deceased_total
        FROM rescue, events_agg, adoptions_agg
        """
    )

    row = db.execute(query, {"city": city, "from_date": from_date, "to_date": to_date}).mappings().one()
    return {
        "rescue_count": _safe_int(row["rescue_count"]),
        "critical_cases_count": _safe_int(row["critical_cases_count"]),
        "sterilizations_total": _safe_int(row["sterilizations_total"]),
        "rabies_vaccinations_total": _safe_int(row["rabies_vaccinations_total"]),
        "adoptions_total": _safe_int(row["adoptions_total"]),
        "deceased_total": _safe_int(row["deceased_total"]),
    }


def get_city_zone_metrics(db: Session, city: str, from_date: date, to_date: date) -> list[dict]:
    query = text(
        """
        WITH rescue AS (
            SELECT
              rc.zone_id,
              COUNT(*)::int AS rescue_count,
              COUNT(*) FILTER (WHERE rc.severity = 'critical')::int AS critical_cases_count
            FROM rescue_cases rc
            JOIN zones z ON z.id = rc.zone_id
            WHERE lower(z.city) = lower(:city)
              AND rc.reported_at::date BETWEEN :from_date AND :to_date
            GROUP BY rc.zone_id
        ),
        events_agg AS (
            SELECT
              e.zone_id,
              COALESCE(SUM((e.counts->>'sterilizations')::int), 0)::int AS sterilizations_total,
              COALESCE(SUM((e.counts->>'rabies_vaccinations')::int), 0)::int AS rabies_vaccinations_total,
              COALESCE(SUM((e.counts->>'deceased')::int), 0)::int AS deceased_total
            FROM events e
            JOIN zones z ON z.id = e.zone_id
            WHERE lower(z.city) = lower(:city)
              AND e.event_date BETWEEN :from_date AND :to_date
            GROUP BY e.zone_id
        ),
        adoptions_agg AS (
            SELECT
              rc.zone_id,
              COUNT(*)::int AS adoptions_total
            FROM adoptions a
            JOIN rescue_cases rc ON rc.id = a.case_id
            JOIN zones z ON z.id = rc.zone_id
            WHERE lower(z.city) = lower(:city)
              AND a.adopted_at::date BETWEEN :from_date AND :to_date
            GROUP BY rc.zone_id
        )
        SELECT
          z.id AS zone_id,
          z.name AS zone_name,
          COALESCE(r.rescue_count, 0)::int AS rescue_count,
          COALESCE(r.critical_cases_count, 0)::int AS critical_cases_count,
          COALESCE(e.sterilizations_total, 0)::int AS sterilizations_total,
          COALESCE(e.rabies_vaccinations_total, 0)::int AS rabies_vaccinations_total,
          COALESCE(a.adoptions_total, 0)::int AS adoptions_total,
          COALESCE(e.deceased_total, 0)::int AS deceased_total
        FROM zones z
        LEFT JOIN rescue r ON r.zone_id = z.id
        LEFT JOIN events_agg e ON e.zone_id = z.id
        LEFT JOIN adoptions_agg a ON a.zone_id = z.id
        WHERE lower(z.city) = lower(:city)
        ORDER BY z.name ASC
        """
    )

    rows = db.execute(query, {"city": city, "from_date": from_date, "to_date": to_date}).mappings().all()
    return [
        {
            "zone_id": row["zone_id"],
            "zone_name": row["zone_name"],
            "rescue_count": _safe_int(row["rescue_count"]),
            "critical_cases_count": _safe_int(row["critical_cases_count"]),
            "sterilizations_total": _safe_int(row["sterilizations_total"]),
            "rabies_vaccinations_total": _safe_int(row["rabies_vaccinations_total"]),
            "adoptions_total": _safe_int(row["adoptions_total"]),
            "deceased_total": _safe_int(row["deceased_total"]),
        }
        for row in rows
    ]


def get_zone_daily_timeseries(db: Session, zone_id: str, from_date: date, to_date: date) -> list[dict]:
    query = text(
        """
        WITH days AS (
          SELECT generate_series(:from_date::date, :to_date::date, interval '1 day')::date AS day
        ),
        rescues AS (
          SELECT reported_at::date AS day, COUNT(*)::int AS rescues
          FROM rescue_cases
          WHERE zone_id = :zone_id
            AND reported_at::date BETWEEN :from_date AND :to_date
          GROUP BY reported_at::date
        ),
        event_counts AS (
          SELECT
            event_date AS day,
            COALESCE(SUM((counts->>'sterilizations')::int), 0)::int AS sterilizations,
            COALESCE(SUM((counts->>'rabies_vaccinations')::int), 0)::int AS vaccinations
          FROM events
          WHERE zone_id = :zone_id
            AND event_date BETWEEN :from_date AND :to_date
          GROUP BY event_date
        )
        SELECT
          d.day,
          COALESCE(r.rescues, 0)::int AS rescues,
          COALESCE(e.sterilizations, 0)::int AS sterilizations,
          COALESCE(e.vaccinations, 0)::int AS vaccinations
        FROM days d
        LEFT JOIN rescues r ON r.day = d.day
        LEFT JOIN event_counts e ON e.day = d.day
        ORDER BY d.day ASC
        """
    )

    rows = db.execute(
        query,
        {"zone_id": zone_id, "from_date": from_date, "to_date": to_date},
    ).mappings().all()

    return [
        {
            "date": row["day"],
            "rescues": _safe_int(row["rescues"]),
            "sterilizations": _safe_int(row["sterilizations"]),
            "vaccinations": _safe_int(row["vaccinations"]),
        }
        for row in rows
    ]

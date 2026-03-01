"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-03-01 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "orgs",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("state", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "zones",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("state", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("centroid_lat", sa.Float(), nullable=False),
        sa.Column("centroid_lng", sa.Float(), nullable=False),
        sa.Column("privacy_level", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("city", "state", "name", name="uq_zones_city_state_name"),
    )

    op.create_table(
        "org_api_keys",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("org_id", sa.String(), nullable=False),
        sa.Column("key_hash", sa.Text(), nullable=False),
        sa.Column("label", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.Column("last_used_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["org_id"], ["orgs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("key_hash"),
    )

    op.create_table(
        "rescue_cases",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("org_id", sa.String(), nullable=False),
        sa.Column("reported_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", sa.String(length=120), nullable=False),
        sa.Column("species", sa.String(length=120), nullable=False),
        sa.Column("sex", sa.String(length=32), nullable=True),
        sa.Column("estimated_age_months", sa.Integer(), nullable=True),
        sa.Column("zone_id", sa.String(), nullable=False),
        sa.Column("severity", sa.String(length=32), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("injury_types", postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column("notes_private", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["org_id"], ["orgs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["zone_id"], ["zones.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_rescue_cases_org_reported_at", "rescue_cases", ["org_id", "reported_at"], unique=False)
    op.create_index("ix_rescue_cases_zone_reported_at", "rescue_cases", ["zone_id", "reported_at"], unique=False)
    op.create_index("ix_rescue_cases_severity", "rescue_cases", ["severity"], unique=False)

    op.create_table(
        "case_media",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("case_id", sa.String(), nullable=False),
        sa.Column("media_type", sa.String(length=32), nullable=False),
        sa.Column("url", sa.Text(), nullable=False),
        sa.Column("visibility", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["case_id"], ["rescue_cases.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_case_media_case_id", "case_media", ["case_id"], unique=False)

    op.create_table(
        "events",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("org_id", sa.String(), nullable=False),
        sa.Column("event_type", sa.String(length=64), nullable=False),
        sa.Column("event_date", sa.Date(), nullable=False),
        sa.Column("city", sa.String(length=120), nullable=False),
        sa.Column("state", sa.String(length=120), nullable=False),
        sa.Column("zone_id", sa.String(), nullable=False),
        sa.Column("counts", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("metadata", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("notes_private", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["org_id"], ["orgs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["zone_id"], ["zones.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_events_org_event_date", "events", ["org_id", "event_date"], unique=False)
    op.create_index("ix_events_city_event_date", "events", ["city", "event_date"], unique=False)
    op.create_index("ix_events_zone_event_date", "events", ["zone_id", "event_date"], unique=False)
    op.create_index("ix_events_event_type", "events", ["event_type"], unique=False)

    op.create_table(
        "adoptions",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("org_id", sa.String(), nullable=False),
        sa.Column("case_id", sa.String(), nullable=False),
        sa.Column("adopted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("adoption_city", sa.String(length=120), nullable=False),
        sa.Column("adoption_state", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["case_id"], ["rescue_cases.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["org_id"], ["orgs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_adoptions_org_adopted_at", "adoptions", ["org_id", "adopted_at"], unique=False)
    op.create_index("ix_adoptions_case_id", "adoptions", ["case_id"], unique=False)
    op.create_index("ix_adoptions_city_adopted_at", "adoptions", ["adoption_city", "adopted_at"], unique=False)

    op.create_table(
        "adoption_followups",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("adoption_id", sa.String(), nullable=False),
        sa.Column("at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(length=64), nullable=False),
        sa.Column("notes_private", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=True),
        sa.ForeignKeyConstraint(["adoption_id"], ["adoptions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_adoption_followups_adoption_id", "adoption_followups", ["adoption_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_adoption_followups_adoption_id", table_name="adoption_followups")
    op.drop_table("adoption_followups")

    op.drop_index("ix_adoptions_city_adopted_at", table_name="adoptions")
    op.drop_index("ix_adoptions_case_id", table_name="adoptions")
    op.drop_index("ix_adoptions_org_adopted_at", table_name="adoptions")
    op.drop_table("adoptions")

    op.drop_index("ix_events_event_type", table_name="events")
    op.drop_index("ix_events_zone_event_date", table_name="events")
    op.drop_index("ix_events_city_event_date", table_name="events")
    op.drop_index("ix_events_org_event_date", table_name="events")
    op.drop_table("events")

    op.drop_index("ix_case_media_case_id", table_name="case_media")
    op.drop_table("case_media")

    op.drop_index("ix_rescue_cases_severity", table_name="rescue_cases")
    op.drop_index("ix_rescue_cases_zone_reported_at", table_name="rescue_cases")
    op.drop_index("ix_rescue_cases_org_reported_at", table_name="rescue_cases")
    op.drop_table("rescue_cases")

    op.drop_table("org_api_keys")
    op.drop_table("zones")
    op.drop_table("orgs")

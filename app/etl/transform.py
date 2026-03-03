"""
transform.py
------------
Builds mart tables from raw_* tables.

mart_course_daily   : per course × date aggregation (joins all domains)
mart_course_summary : full-period rollup per course (used by dashboard)

NPS calculation (per batch of surveys):
    NPS = (% Promoters − % Detractors) × 100
    Promoter  : nps >= 9
    Detractor : nps <= 6
"""

import os
import sys
import time
from sqlalchemy import create_engine, text

_ssl = os.environ.get("DB_SSLMODE", "")
_ssl_param = f"?sslmode={_ssl}" if _ssl else ""
DB_URL = (
    f"postgresql+psycopg2://{os.environ['DB_USER']}:{os.environ['DB_PASSWORD']}"
    f"@{os.environ['DB_HOST']}:{os.environ['DB_PORT']}/{os.environ['DB_NAME']}{_ssl_param}"
)

# ── DDL for mart tables ──────────────────────────────────────────────────────
MART_DAILY_SQL = """
DROP TABLE IF EXISTS mart_course_daily;

CREATE TABLE mart_course_daily AS
WITH all_dates AS (
    SELECT DISTINCT course_id, date::date AS date FROM raw_reservations
    UNION
    SELECT DISTINCT course_id, date::date AS date FROM raw_web_traffic
    UNION
    SELECT DISTINCT course_id, date::date AS date FROM raw_surveys
),
res_agg AS (
    SELECT course_id,
           date::date AS date,
           SUM(passengers) AS total_passengers,
           SUM(revenue)    AS total_revenue
    FROM raw_reservations
    GROUP BY course_id, date::date
),
traffic_agg AS (
    SELECT course_id,
           date::date AS date,
           SUM(sessions) AS sessions,
           SUM(cv)       AS cv,
           -- Recalculate CVR from summed values to avoid averaging averages
           CASE WHEN SUM(sessions) > 0
                THEN SUM(cv)::NUMERIC / SUM(sessions)
                ELSE 0 END AS cvr
    FROM raw_web_traffic
    GROUP BY course_id, date::date
),
survey_agg AS (
    SELECT course_id,
           date::date AS date,
           AVG(satisfaction_score)                                              AS avg_satisfaction,
           COUNT(*)                                                              AS survey_count,
           -- NPS: (promoters - detractors) / total * 100
           ROUND(
               (SUM(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END)
              - SUM(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END))
              / NULLIF(COUNT(*), 0) * 100
           , 1)                                                                  AS nps_score
    FROM raw_surveys
    GROUP BY course_id, date::date
)
SELECT
    ad.course_id,
    ad.date,
    COALESCE(r.total_passengers, 0)   AS total_passengers,
    COALESCE(r.total_revenue,    0)   AS total_revenue,
    COALESCE(t.sessions,         0)   AS sessions,
    COALESCE(t.cv,               0)   AS cv,
    COALESCE(t.cvr,              0.0) AS cvr,
    s.avg_satisfaction,
    COALESCE(s.survey_count,     0)   AS survey_count,
    s.nps_score
FROM all_dates ad
LEFT JOIN res_agg     r ON ad.course_id = r.course_id AND ad.date = r.date
LEFT JOIN traffic_agg t ON ad.course_id = t.course_id AND ad.date = t.date
LEFT JOIN survey_agg  s ON ad.course_id = s.course_id AND ad.date = s.date;

CREATE INDEX idx_mart_daily_course_date ON mart_course_daily (course_id, date);
"""

MART_SUMMARY_SQL = """
DROP TABLE IF EXISTS mart_course_summary;

CREATE TABLE mart_course_summary AS
WITH survey_nps AS (
    -- Calculate NPS for the entire period per course
    SELECT
        course_id,
        ROUND(
            (SUM(CASE WHEN nps >= 9 THEN 1.0 ELSE 0.0 END)
           - SUM(CASE WHEN nps <= 6 THEN 1.0 ELSE 0.0 END))
           / NULLIF(COUNT(*), 0) * 100
        , 1) AS period_nps,
        AVG(satisfaction_score) AS period_avg_satisfaction,
        COUNT(*)                AS total_survey_count
    FROM raw_surveys
    GROUP BY course_id
)
SELECT
    cm.course_id,
    cm.course_name,
    cm.area,
    cm.duration_hours,
    cm.season_tag,
    cm.price,

    -- Reservations rollup
    COALESCE(SUM(mcd.total_passengers), 0)                       AS total_passengers,
    COALESCE(SUM(mcd.total_revenue),    0)                       AS total_revenue,

    -- Web traffic rollup
    COALESCE(SUM(mcd.sessions), 0)                               AS total_sessions,
    -- CVR: only average days that had actual traffic
    ROUND(COALESCE(
        AVG(CASE WHEN mcd.sessions > 0 THEN mcd.cvr END), 0
    )::NUMERIC, 4)                                               AS avg_cvr,

    -- Survey metrics (period-level NPS is more stable than daily avg)
    ROUND(COALESCE(sn.period_avg_satisfaction, 0)::NUMERIC, 2)  AS avg_satisfaction,
    COALESCE(sn.total_survey_count, 0)                          AS total_survey_count,
    COALESCE(sn.period_nps, 0)                                  AS avg_nps

FROM raw_course_master cm
LEFT JOIN mart_course_daily  mcd ON cm.course_id = mcd.course_id
LEFT JOIN survey_nps          sn  ON cm.course_id = sn.course_id
GROUP BY
    cm.course_id, cm.course_name, cm.area,
    cm.duration_hours, cm.season_tag, cm.price,
    sn.period_avg_satisfaction, sn.total_survey_count, sn.period_nps;
"""

# ── Runner ───────────────────────────────────────────────────────────────────
def wait_for_db(engine, retries: int = 10, delay: float = 2.0):
    for attempt in range(retries):
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return
        except Exception as e:
            print(f"  Waiting for DB... ({attempt + 1}/{retries}): {e}")
            time.sleep(delay)
    print("  ERROR: DB unavailable.")
    sys.exit(1)


def run_sql(engine, label: str, sql: str):
    print(f"  Building {label}...")
    with engine.begin() as conn:
        conn.execute(text(sql))
    print(f"  {label}: OK")


def verify_counts(engine):
    tables = [
        "raw_course_master", "raw_reservations", "raw_web_traffic",
        "raw_surveys", "mart_course_daily", "mart_course_summary",
    ]
    print("  Row counts:")
    with engine.connect() as conn:
        for t in tables:
            result = conn.execute(text(f"SELECT COUNT(*) FROM {t}"))
            count = result.scalar()
            print(f"    {t:<30} {count:>7,}")


def main():
    print("[transform] Starting...")
    engine = create_engine(DB_URL)
    wait_for_db(engine)

    run_sql(engine, "mart_course_daily",   MART_DAILY_SQL)
    run_sql(engine, "mart_course_summary", MART_SUMMARY_SQL)

    verify_counts(engine)
    print("[transform] Done.")


if __name__ == "__main__":
    main()

from pathlib import Path
import os
from dotenv import load_dotenv
import psycopg2
from typing import Optional


# грузим .env по абсолютному пути
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / "config" / ".env")

DB_CFG = dict(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=os.getenv("POSTGRES_PORT", "5432"),
    dbname=os.getenv("POSTGRES_DB"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
)

def _connect():
    return psycopg2.connect(**DB_CFG)

def fetch_daily_metrics(date_from: Optional[str] = None,
                        date_to:   Optional[str] = None):
    """
    Возвращает список списков с заголовками:
    [ ["metric_date", "attempts_total", "attempts_success", "success_rate_pct",
       "unique_users", "submits_total", "runs_total"],
      [...], ... ]
    Фильтры по дате опциональны (формат 'YYYY-MM-DD')
    """
    headers = ["metric_date", "attempts_total", "attempts_success",
               "success_rate_pct", "unique_users", "submits_total", "runs_total"]

    sql = """
    SELECT
        (metric_date::date)::text                            AS metric_date,   -- строка
        attempts_total::bigint                               AS attempts_total,
        attempts_success::bigint                             AS attempts_success,
        success_rate_pct::float8                             AS success_rate_pct,  -- <- было Decimal
        unique_users::bigint                                 AS unique_users,
        submits_total::bigint                                AS submits_total,
        runs_total::bigint                                   AS runs_total
    FROM daily_metrics
    WHERE (%(date_from)s IS NULL OR metric_date::date >= %(date_from)s::date)
      AND (%(date_to)s   IS NULL OR metric_date::date <= %(date_to)s::date)
    ORDER BY metric_date;
    """

    with _connect() as conn, conn.cursor() as cur:
        cur.execute(sql, {"date_from": date_from, "date_to": date_to})
        rows = cur.fetchall()

    data = [headers]
    data.extend(rows)
    return data

def fetch_course_daily_metrics(date_from: Optional[str] = None,
                               date_to:   Optional[str] = None):
    """
    Возвращает список списков с заголовками:
    [ ["metric_date","course_id","attempts_total","attempts_success","success_rate_pct",
       "unique_users","submits_total","runs_total"], [...], ... ]
    """
    headers = ["metric_date", "course_id", "attempts_total", "attempts_success",
               "success_rate_pct", "unique_users", "submits_total", "runs_total"]

    sql = """
    SELECT
        (metric_date::date)::text                            AS metric_date,
        course_id                                            AS course_id,
        attempts_total::bigint                               AS attempts_total,
        attempts_success::bigint                             AS attempts_success,
        success_rate_pct::float8                             AS success_rate_pct,  -- <- float
        unique_users::bigint                                 AS unique_users,
        submits_total::bigint                                AS submits_total,
        runs_total::bigint                                   AS runs_total
    FROM course_daily_metrics
    WHERE (%(date_from)s IS NULL OR metric_date::date >= %(date_from)s::date)
      AND (%(date_to)s   IS NULL OR metric_date::date <= %(date_to)s::date)
    ORDER BY metric_date, course_id;
    """

    with _connect() as conn, conn.cursor() as cur:
        cur.execute(sql, {"date_from": date_from, "date_to": date_to})
        rows = cur.fetchall()

    data = [headers]
    data.extend(rows)
    return data

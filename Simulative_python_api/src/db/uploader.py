import os
import json
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


def _load_db_params() -> dict:
    """
    Загружает config/.env и возвращает параметры подключения к Postgres.
    Бросает понятную ошибку, если чего-то не хватает.
    """
    env_path = Path(__file__).resolve().parents[2] / "config" / ".env"
    if not env_path.exists():
        raise FileNotFoundError(f".env не найден по пути: {env_path}")
    load_dotenv(env_path)

    params = {
        "host": os.getenv("POSTGRES_HOST"),
        "port": os.getenv("POSTGRES_PORT"),
        "user": os.getenv("POSTGRES_USER"),
        "password": os.getenv("POSTGRES_PASSWORD"),
        "dbname": os.getenv("POSTGRES_DB"),
    }
    missing = [k for k, v in params.items() if not v]
    if missing:
        raise ValueError(f"В .env отсутствуют переменные: {', '.join(missing)}")
    return params


def _to_bool(value):
    """Преобразует 0/1/строки в True/False/None для BOOLEAN в Postgres."""
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value == 1
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("true", "t", "1", "yes", "y"):
            return True
        if v in ("false", "f", "0", "no", "n"):
            return False
    return None


def upload_events(data: list) -> None:
    """
    Создаёт таблицу raw_events (если ещё нет) и загружает в неё записи.
    Ожидает список словарей (как вернул API).
    """
    params = _load_db_params()

    conn = psycopg2.connect(**params)
    try:
        with conn:
            with conn.cursor() as cur:

                # создаём таблицу (id, нужные поля и сырой JSON)
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS raw_events (
                        id SERIAL PRIMARY KEY,
                        lti_user_id TEXT,
                        passback_params TEXT,
                        lis_result_sourcedid TEXT,
                        lis_outcome_service_url TEXT,
                        is_correct BOOLEAN,
                        attempt_type TEXT,
                        created_at TIMESTAMP,
                        raw_json JSONB
                    );
                    """
                )

                insert_sql = """
                    INSERT INTO raw_events (
                        lti_user_id,
                        passback_params,
                        lis_result_sourcedid,
                        lis_outcome_service_url,
                        is_correct,
                        attempt_type,
                        created_at,
                        raw_json
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
                """

                for event in data:
                    cur.execute(
                        insert_sql,
                        (
                            event.get("lti_user_id"),
                            event.get("passback_params"),
                            event.get("lis_result_sourcedid"),
                            event.get("lis_outcome_service_url"),
                            _to_bool(event.get("is_correct")),
                            event.get("attempt_type"),
                            event.get("created_at"),
                            json.dumps(event, ensure_ascii=False),
                        ),
                    )
        # если дошли сюда без исключений — всё успешно
        print("✅ Данные успешно загружены в raw_events!")
    finally:
        conn.close()

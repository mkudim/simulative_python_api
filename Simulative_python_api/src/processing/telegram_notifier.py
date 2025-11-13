from pathlib import Path
from dotenv import load_dotenv
import os
import requests
from typing import List, Dict

def _load_creds():
    env_path = Path(__file__).resolve().parents[2] / "config" / ".env"
    load_dotenv(env_path)
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        raise ValueError("TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID не заданы в .env")
    return token, chat_id

def send_message(text: str) -> None:
    token, chat_id = _load_creds()
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    requests.post(url, data={"chat_id": chat_id, "text": text, "parse_mode": "HTML"}, timeout=20)

def build_summary(start: str, end: str, data: List[Dict]) -> str:
    attempts_total = len(data)
    attempts_success = sum(1 for d in data if d.get("is_correct") in (1, True, "1", "true", "t"))
    unique_users = len({d.get("lti_user_id") for d in data if d.get("lti_user_id")})
    submits_total = sum(1 for d in data if d.get("attempt_type") == "submit")
    runs_total = sum(1 for d in data if d.get("attempt_type") == "run")

    rate = (attempts_success / attempts_total * 100) if attempts_total else 0.0
    lines = [
        "📊 <b>Отчёт по грейдеру</b>",
        f"⏱️ Интервал (UTC): <code>{start}</code> → <code>{end}</code>",
        f"— Всего попыток: <b>{attempts_total}</b>",
        f"— Успешных: <b>{attempts_success}</b> ({rate:.2f}%)",
        f"— Уникальных пользователей: <b>{unique_users}</b>",
        f"— Submit: <b>{submits_total}</b> | Run: <b>{runs_total}</b>",
        "✅ Загрузка в БД выполнена.",
    ]
    return "\n".join(lines)

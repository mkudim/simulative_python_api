from pathlib import Path
import os
import gspread
from google.oauth2.service_account import Credentials
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / "config" / ".env")

def _client():
    creds_path_env = os.getenv("GOOGLE_CREDENTIALS_PATH")
    sheet_id = os.getenv("GOOGLE_SHEETS_ID")

    creds_file = Path(creds_path_env)
    if not creds_file.is_absolute():
        creds_file = PROJECT_ROOT / creds_path_env
    if not creds_file.exists():
        raise FileNotFoundError(f"Не найден файл ключа: {creds_file}")

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_file(str(creds_file), scopes=scopes)
    gc = gspread.authorize(creds)
    sh = gc.open_by_key(sheet_id)
    return sh

def _get_or_create_worksheet(sh, title: str):
    try:
        return sh.worksheet(title)
    except gspread.WorksheetNotFound:
        # создаём лист, если нет
        return sh.add_worksheet(title=title, rows=100, cols=20)

def upload_to_gsheet(data: list[list], sheet_title: str = "Sheet1"):
    """
    Записывает весь data (list of lists) в указанный лист.
    Полностью очищает лист и пишет с A1.
    """
    sh = _client()
    ws = _get_or_create_worksheet(sh, sheet_title)
    ws.clear()
    if data:
        ws.update("A1", data)
    print(f"✅ Данные записаны в лист '{sheet_title}' Google Sheets!")

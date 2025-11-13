from __future__ import annotations
import logging
from pathlib import Path
from datetime import datetime, timedelta

LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

def _today_log_path() -> Path:
    """Имя файла лога по текущей дате."""
    return LOG_DIR / f"{datetime.utcnow().date()}.log"  # UTC, как и API

def get_logger(name: str = "sim_api") -> logging.Logger:
    """
    Глобальный логгер проекта с 2 хендлерами: консоль + файл за сегодня.
    Конфигурируется один раз (повторные вызовы не добавляют хендлеры).
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # уже настроен

    logger.setLevel(logging.INFO)
    fmt = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # консоль
    sh = logging.StreamHandler()
    sh.setLevel(logging.INFO)
    sh.setFormatter(fmt)
    logger.addHandler(sh)

    # файл
    fh = logging.FileHandler(_today_log_path(), encoding="utf-8")
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)
    logger.addHandler(fh)

    # не пропускать сообщения на root
    logger.propagate = False
    return logger

def purge_old_logs(days_to_keep: int = 3) -> None:
    """
    Удаляет все .log в папке logs, кроме файлов за последние `days_to_keep` дней.
    Имена файлов должны быть в формате YYYY-MM-DD.log
    """
    cutoff = datetime.utcnow().date() - timedelta(days=days_to_keep - 1)
    for p in LOG_DIR.glob("*.log"):
        try:
            date_part = p.stem  # "YYYY-MM-DD"
            file_date = datetime.strptime(date_part, "%Y-%m-%d").date()
        except ValueError:
            # неожиданные имена не трогаем
            continue
        if file_date < cutoff:
            p.unlink(missing_ok=True)

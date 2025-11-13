from api.api_client import APIClient
from db.uploader import upload_events
from logging_config.logger import get_logger, purge_old_logs
from processing.telegram_notifier import build_summary, send_message

logger = get_logger()
purge_old_logs(days_to_keep=3)

if __name__ == "__main__":
    print("Handlers:", logger.handlers)

    try:
        start = "2025-04-12 00:00:00.000000"
        end   = "2025-04-12 01:00:00.000000"

        logger.info(f"Старт выгрузки: {start} → {end}")

        client = APIClient()

        logger.info("Запрос данных у API…")
        data = client.fetch_data(start, end)
        logger.info(f"Данные получены: {len(data)} записей")

        print(data[:3])  # первые записи для проверки
        logger.info("Начинаем загрузку данных в PostgreSQL…")

        upload_events(data)

        report = build_summary(start, end, data)
        send_message(report)

        logger.info("✅ Загрузка данных завершена успешно")
        print("✅ Данные успешно загружены в PostgreSQL!")

    except Exception:
        logger.exception("❌ Критическая ошибка при выполнении пайплайна")
        send_message("❌ Критическая ошибка при выполнении пайплайна. Подробности в логах.")
        raise

from gsheets.uploader import upload_to_gsheet

if __name__ == "__main__":
    test_data = [
        ["metric_date", "attempts_total", "success_rate_pct"],
        ["2025-04-12", 21, 33.3],
        ["2025-04-13", 18, 44.5],
    ]
    upload_to_gsheet(test_data)

from aggregation.exporter import fetch_daily_metrics, fetch_course_daily_metrics
from gsheets.uploader import upload_to_gsheet

# --- экспорт агрегатов в Google Sheets ---
daily = fetch_daily_metrics()
upload_to_gsheet(daily, sheet_title="daily_metrics")

course_daily = fetch_course_daily_metrics()
upload_to_gsheet(course_daily, sheet_title="course_daily_metrics")


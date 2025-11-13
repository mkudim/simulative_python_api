import os
from pathlib import Path
import requests
from dotenv import load_dotenv


class APIClient:
    """
    Класс для работы с API Simulative.
    Загружает переменные из .env, формирует URL и делает запрос.
    """

    def __init__(self):
        # Явно укажем путь до config/.env (из src/api -> корень -> config/.env)
        env_path = Path(__file__).resolve().parents[2] / "config" / ".env"
        load_dotenv(env_path)

        self.client = os.getenv("CLIENT")
        self.client_key = os.getenv("CLIENT_KEY")
        self.base_url = "https://b2b.itresume.ru/api/statistics"

        if not self.client or not self.client_key:
            raise ValueError("CLIENT или CLIENT_KEY не найдены в .env")

    def build_url(self, start: str, end: str) -> str:
        """
        Формируем URL для запроса к API.
        """
        return f"{self.base_url}?client={self.client}&client_key={self.client_key}&start={start}&end={end}"

    def fetch_data(self, start: str, end: str):
        """
        Выполняет GET-запрос и возвращает данные.
        """
        url = self.build_url(start, end)

        response = requests.get(url)
        response.raise_for_status()  # если ошибка — остановит программу

        return response.json()

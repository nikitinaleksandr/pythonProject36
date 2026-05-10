
from abc import ABC, abstractmethod
import requests
from typing import Dict, Any, Optional



class BaseAPIClient(ABC):
    """
    Абстрактный базовый класс для работы с API различных сервисов.


    Определяет общий интерфейс для всех клиентов API и содержит вспомогательный метод
    для выполнения HTTP‑запросов с обработкой ошибок.
    """

    def __init__(self, base_url: str, timeout: int = 10):
        """
        Инициализация клиента API.

        Args:
            base_url (str): Базовый URL API сервиса.
            timeout (int): Таймаут для HTTP‑запросов в секундах (по умолчанию 10).
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        # Устанавливаем общие заголовки
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    @abstractmethod
    def get_data(self, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Абстрактный метод для получения данных из API.

        Должен быть реализован в дочерних классах с учётом специфики конкретного API.

        Args:
            **kwargs: Произвольные аргументы, специфичные для реализации.

        Returns:
            Optional[Dict]: Словарь с данными или None в случае ошибки.
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Абстрактный метод для проверки доступности API.

        Возвращает True, если сервис доступен и отвечает корректно, иначе False.

        Returns:
            bool: Статус доступности API.
        """
        pass

    def _make_request(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Вспомогательный метод для выполнения HTTP‑запросов к API.

        Обрабатывает ошибки сети, таймауты и некорректные ответы.

        Args:
            endpoint (str): Эндпоинт API (например, '/search' или '/states/all').
            params (Optional[Dict]): Параметры запроса (передаются как query‑параметры).
            headers (Optional[Dict]): Дополнительные заголовки для конкретного запроса.

        Returns:
            Optional[Dict]: JSON‑ответ от сервера или None при ошибке.
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        # Объединяем заголовки: общие + специфические для запроса
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)

        try:
            response = self.session.get(
                url,
                params=params,
                headers=request_headers,
                timeout=self.timeout
            )
            # Проверяем HTTP‑статус: 4xx/5xx вызывают исключение
            response.raise_for_status()

            # Пытаемся распарсить JSON
            return response.json()

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к {url}: {e}")
            return None
        except ValueError as e:  # Ошибка парсинга JSON
            print(f"Не удалось распарсить JSON от {url}: {e}")
            return None

    def close(self):
        """Закрывает сессию requests, освобождая ресурсы."""
        self.session.close()



# Пример использования (можно оставить как комментарий для справки):
"""
# Создание клиента
client = SomeAPIClient("https://api.example.com")


# Получение данных
data = client.get_data(param1="value1", param2="value2")

# Проверка доступности
if client.is_available():
    print("API доступно")

# Закрытие сессии.
client.close()
"""
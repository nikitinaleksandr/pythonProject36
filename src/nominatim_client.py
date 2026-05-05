from src.api_base import BaseAPIClient
from typing import Dict, Any, Optional



class NominatimClient(BaseAPIClient):
    """
    Клиент для работы с API Nominatim (OpenStreetMap).

    Используется для получения географических координат и информации о локациях.

    Документация API: https://nominatim.org/release-docs/develop/api/Search/
    Политика использования: https://operations.osmfoundation.org/policies/nominatim/
    """

    def __init__(self, user_agent: str = "FlightTrackerApp"):
        """
        Инициализация клиента Nominatim.

        Важно: Nominatim требует указания User-Agent.

        Args:
            user_agent (str): Идентификатор приложения для HTTP-заголовка User-Agent.
                              Рекомендуется включить email для больших объёмов запросов.
        """
        super().__init__("https://nominatim.openstreetmap.org")
        # Устанавливаем User-Agent согласно политике использования Nominatim
        self.session.headers.update({
            'User-Agent': user_agent
        })

    def get_data(self, country_name: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Реализация абстрактного метода для получения данных о стране.

        Args:
            country_name (str): Название страны для поиска.
            **kwargs: Дополнительные параметры для API Nominatim.

        Returns:
            Optional[Dict]: Словарь с информацией о стране или None в случае ошибки.
        """
        return self.get_country_coordinates(country_name, **kwargs)

    def get_country_coordinates(self, country_name: str, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Получает географические координаты и bounding box для указанной страны.

        Args:
            country_name (str): Название страны.
            **kwargs: Дополнительные параметры запроса (например, language, limit).

        Returns:
            Optional[Dict]: Словарь с координатами и метаинформацией или None.
        """
        # Базовые параметры запроса
        params = {
            'q': country_name,
            'format': 'json',
            'addressdetails': '1',  # Включаем детализированный адрес
            'limit': 1,
            'countrycodes': 'worldwide'  # Поиск по всем странам
        }

        # Добавляем дополнительные параметры, если переданы
        params.update(kwargs)

        data = self._make_request("/search", params)

        if data and isinstance(data, list) and len(data) > 0:
            result = data[0]
            try:
                # Преобразуем boundingbox в числа
                bbox_str = result.get('boundingbox', [])
                bbox = [float(x) for x in bbox_str] if bbox_str else None

                # Извлекаем структурированную информацию о стране
                address = result.get('address', {})
                country_info = address.get('country', '')
                country_code = address.get('country_code', '')

                return {
                    'name': result.get('display_name', ''),
                    'country': country_info,
            'country_code': country_code,
            'lat': float(result.get('lat', 0.0)),
            'lon': float(result.get('lon', 0.0)),
            'boundingbox': bbox,
            'importance': result.get('importance', 0.0),
            'osm_id': result.get('osm_id'),
            'osm_type': result.get('osm_type'),
            'raw_response': result  # Сохраняем сырой ответ для отладки
                }
            except (ValueError, TypeError) as e:
                print(f"Ошибка преобразования данных для страны {country_name}: {e}")
                return None
        return None

    def is_available(self) -> bool:
        """
        Проверяет доступность API Nominatim путём отправки тестового запроса.

        Returns:
            bool: True, если API доступно и отвечает корректно, иначе False.
        """
        test_params = {
            'q': 'Russia',
            'format': 'json',
            'limit': 1
        }
        response = self._make_request("/search", test_params)
        return isinstance(response, list) and len(response) > 0

    def reverse_geocode(self, lat: float, lon: float, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Обратное геокодирование: получает информацию о локации по координатам.

        Опциональный метод для расширения функциональности.

        Args:
            lat (float): Широта.
            lon (float): Долгота.
            **kwargs: Дополнительные параметры.

        Returns:
            Optional[Dict]: Информация о локации или None.
        """
        params = {
            'lat': lat,
            'lon': lon,
            'format': 'json',
            'addressdetails': '1'
        }
        params.update(kwargs)
        return self._make_request("/reverse", params)
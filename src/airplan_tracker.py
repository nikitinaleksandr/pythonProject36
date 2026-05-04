
from abc import ABC, abstractmethod
import requests
from typing import Dict, List, Optional

class BaseAPIClient(ABC):
    """
    Абстрактный класс для работы с различными API.
    Определяет общий интерфейс для всех клиентов API.
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.session = requests.Session()

    @abstractmethod
    def get_data(self, **kwargs) -> Optional[Dict]:
        """
        Абстрактный метод для получения данных из API.
        Должен быть реализован в дочерних классах.
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """
        Абстрактный метод для проверки доступности API.
        Должен быть реализован в дочерних классах.
        """
        pass

    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """
        Вспомогательный метод для выполнения HTTP-запросов.
        """
        try:
            url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Ошибка при запросе к {url}: {e}")
            return None

class NominatimClient(BaseAPIClient):
    """
    Клиент для работы с API Nominatim (OpenStreetMap).
    Используется для получения географических координат стран.
    """

    def __init__(self):
        super().__init__("https://nominatim.openstreetmap.org")
        # Устанавливаем заголовок User-Agent согласно правилам использования Nominatim
        self.session.headers.update({
            'User-Agent': 'MyFlightTracker/1.0'
        })

    def get_country_coordinates(self, country_name: str) -> Optional[Dict]:
        """
        Получает географические координаты (широта, долгота) для указанной страны.

        Args:
            country_name (str): Название страны.

        Returns:
            Optional[Dict]: Словарь с координатами или None в случае ошибки.
        """
        params = {
            'q': country_name,
            'format': 'json',
            'country': '',  # Ограничиваем поиск странами
            'limit': 1
        }
        data = self._make_request("/search", params)
        if data and isinstance(data, list) and len(data) > 0:
            result = data[0]
            return {
                'name': result.get('display_name'),
                'lat': float(result.get('lat')),
                'lon': float(result.get('lon')),
                'boundingbox': result.get('boundingbox')
            }
        return None

    def is_available(self) -> bool:
        """
        Проверяет доступность API Nominatim.
        """
        test_params = {'q': 'Russia', 'format': 'json', 'limit': 1}
        response = self._make_request("/search", test_params)
        return response is not None

class OpenSkyClient(BaseAPIClient):
    """
    Клиент для работы с API OpenSky Network.
    Используется для получения информации о самолётах в воздушном пространстве.
    """

    def __init__(self, username: str = None, password: str = None):
        super().__init__("https://opensky-network.org/api")
        if username and password:
            self.session.auth = (username, password)

    def get_aircraft_in_country(self, country_coords: Dict) -> Optional[List[Dict]]:
        """
        Получает информацию о самолётах в воздушном пространстве указанной страны.

        Args:
            country_coords (Dict): Словарь с координатами страны (lat, lon, boundingbox).

        Returns:
            Optional[List[Dict]]: Список самолётов или None в случае ошибки.
        """
        if not country_coords.get('boundingbox'):
            print("Для получения данных о самолётах необходимы координаты boundingbox страны")
            return None
        # Преобразуем boundingbox в параметры для API OpenSky
        bbox = country_coords['boundingbox']
        params = {
            'lamin': bbox[0],  # нижняя широта
            'lomin': bbox[1],  # левая долгота
            'lamax': bbox[2],  # верхняя широта
            'lomax': bbox[3]   # правая долгота
        }
        data = self._make_request("/states/all", params)
        if data and 'states' in data:
            # Преобразуем данные в удобный формат
            aircrafts = []
            for state in data['states']:
                aircrafts.append({
                    'icao24': state[0],
                    'callsign': state[1].strip() if state[1] else None,
                    'origin_country': state[2],
                    'latitude': state[6],
                    'longitude': state[5],
                    'altitude': state[7],  # в метрах
                    'velocity': state[9],  # в м/с
                    'heading': state[10],  # в градусах
                    'vertical_rate': state[11],  # вертикальная скорость
                    'squawk': state[12],
                    'time_position': state[4],
                    'last_contact': state[3]
                })
            return aircrafts
        return None

    def is_available(self) -> bool:
        """
        Проверяет доступность API OpenSky.
        """
        response = self._make_request("/states/all")
        return response is not None

class FlightTracker:
    """
    Объединённый класс для отслеживания самолётов в воздушном пространстве стран.
    Использует Nominatim для получения координат и OpenSky для данных о самолётах.
    """

    def __init__(self, opensky_username: str = None, opensky_password: str = None):
        self.nominatim = NominatimClient()
        self.opensky = OpenSkyClient(opensky_username, opensky_password)

    def get_aircrafts_in_country(self, country_name: str) -> Optional[Dict]:
        """
        Основной метод: получает информацию о самолётах в воздушном пространстве страны.

        Args:
            country_name (str): Название страны.

        Returns:
            Optional[Dict]: Словарь с данными о стране и самолётах или None.
        """
        # Проверяем доступность сервисов
        if not self.nominatim.is_available():
            print("Сервис Nominatim недоступен")
            return None
        if not self.opensky.is_available():
            print("Сервис OpenSky недоступен")
            return None
        # Получаем координаты страны
        country_data = self.nominatim.get_country_coordinates(country_name)
        if not country_data:
            print(f"Не удалось получить координаты для страны: {country_name}")
            return None
        # Получаем информацию о самолётах
        aircrafts = self.opensky.get_aircraft_in_country(country_data)
        if aircrafts is None:
            print(f"Не удалось получить данные о самолётах для страны: {country_name}")
            return None
        return {
            'country': country_data,
            'aircrafts': aircrafts,
            'count': len(aircrafts)
        }
from src.api_base import BaseAPIClient
from typing import Dict, Any, Optional, List


class OpenSkyClient(BaseAPIClient):
    """
    Клиент для работы с API OpenSky Network.

    Используется для получения информации о воздушных судах в реальном времени.

    Документация API: https://opensky-network.github.io/opensky-api/rest.html
    """

    def __init__(self, username: str = None, password: str = None):
        """
        Инициализация клиента OpenSky.

        Args:
            username (str, optional): Имя пользователя для аутентификации (требуется для полного доступа).
            password (str, optional): Пароль для аутентификации.
        """
        super().__init__("https://opensky-network.org/api")
        if username and password:
            self.session.auth = (username, password)

    def get_data(self, bounding_box: List[float], **kwargs) -> Optional[Dict[str, Any]]:
        """
        Реализация абстрактного метода для получения данных о самолётах.

        Args:
            bounding_box (List[float]): Границы области поиска в формате [lamin, lomin, lamax, lomax].
            **kwargs: Дополнительные параметры запроса.

        Returns:
            Optional[Dict]: Словарь с данными о самолётах или None в случае ошибки.
        """
        return self.get_aircraft_in_area(bounding_box, **kwargs)

    def get_aircraft_in_area(self, bounding_box: List[float], **kwargs) -> Optional[Dict[str, Any]]:
        """
        Получает информацию о воздушных судах в заданной области.

        Args:
            bounding_box (List[float]): Координаты границ области поиска:
                [нижняя широта, левая долгота, верхняя широта, правая долгота].
            **kwargs: Дополнительные параметры запроса (например, time).

        Returns:
            Optional[Dict]: Данные о самолётах в указанной области или None.
        """
        # Проверяем корректность bounding box
        if not bounding_box or len(bounding_box) != 4:
            print("Ошибка: bounding_box должен содержать 4 значения: [lamin, lomin, lamax, lomax]")
            return None

        lamin, lomin, lamax, lomax = bounding_box

        # Проверяем валидность координат
        if not self._is_valid_coordinates(lamin, lomin, lamax, lomax):
            print("Ошибка: некорректные координаты bounding_box")
            return None

        params = {
            'lamin': lamin,
            'lomin': lomin,
            'lamax': lamax,
            'lomax': lomax
        }
        params.update(kwargs)

        data = self._make_request("/states/all", params)
        if data and 'states' in data:
            # Преобразуем сырые данные в структурированный формат
            aircrafts = self._parse_aircraft_states(data['states'])
            return {
                'time': data.get('time'),
                'total_aircrafts': len(aircrafts),
                'aircrafts': aircrafts
            }
        return None

    def _is_valid_coordinates(self, lamin: float, lomin: float, lamax: float, lomax: float) -> bool:
        """
        Проверяет валидность географических координат.

        Args:
            lamin, lomin, lamax, lomax (float): Координаты bounding box.

        Returns:
            bool: True, если координаты корректны, иначе False.
        """
        # Широта: -90 до 90
        # Долгота: -180 до 180
        return (
            -90 <= lamin <= 90 and
            -90 <= lamax <= 90 and
            -180 <= lomin <= 180 and
            -180 <= lomax <= 180 and
            lamin < lamax and
            lomin < lomax
        )

    def _parse_aircraft_states(self, states: List) -> List[Dict[str, Any]]:
        """
        Парсит сырые данные о состоянии воздушных судов от OpenSky API.

        Args:
            states (List): Сырые данные от API (список списков).

        Returns:
            List[Dict]: Структурированный список самолётов.
        """
        aircrafts = []
        for state in states:
            if not state or len(state) < 15:  # Минимальное количество полей
                continue

            try:
                aircraft = {
                    'icao24': state[0],  # ICAO 24-bit address
                    'callsign': self._clean_callsign(state[1]),  # Позывной
                    'origin_country': state[2],  # Страна происхождения
                    'last_contact': state[3],  # Время последнего контакта (UNIX timestamp)
            'longitude': state[5],  # Долгота
            'latitude': state[6],  # Широта
            'baro_altitude': state[7],  # Барометрическая высота (м)
            'on_ground': state[8],  # На земле? (boolean)
            'velocity': state[9],  # Скорость (м/с)
            'heading': state[10],  # Курс (градусы)
            'vertical_rate': state[11],  # Вертикальная скорость (м/с)
            'sensors': state[12],  # ID датчиков, которые обнаружили самолёт
            'geo_altitude': state[13],  # Геометрическая высота (м)
            'squawk': state[14],  # Код ответчика (squawk)
            'spi': state[15],  # Специальный индикатор положения
            'position_source': state[16]  # Источник данных о позиции
                }
                aircrafts.append(aircraft)
            except (IndexError, TypeError) as e:
                print(f"Ошибка парсинга данных самолёта: {e}")
                continue
        return aircrafts

    def _clean_callsign(self, callsign: str) -> Optional[str]:
        """
        Очищает позывной от лишних пробелов и NULL-значений.

        Args:
            callsign (str): Исходный позывной.

        Returns:
            Optional[str]: Очищенный позывной или None.
        """
        if not callsign or callsign.strip() == '' or callsign == 'NULL':
            return None
        return callsign.strip()

    def is_available(self) -> bool:
        """
        Проверяет доступность API OpenSky путём отправки тестового запроса.

        Returns:
            bool: True, если API доступно и отвечает корректно, иначе False.
        """
        # Используем небольшой bounding box для тестового запроса
        test_bbox = [52.0, 13.0, 53.0, 14.0]  # Область вокруг Берлина
        response = self.get_aircraft_in_area(test_bbox, _test=True)
        return response is not None and response.get('total_aircrafts', 0) >= 0

    def get_all_aircraft(self) -> Optional[Dict[str, Any]]:
        """
        Получает информацию обо всех воздушных судах (без ограничения по области).

        Returns:
            Optional[Dict]: Данные обо всех самолётах или None.
        """
        data = self._make_request("/states/all")
        if data and 'states' in data:
            aircrafts = self._parse_aircraft_states(data['states'])
            return {
                'time': data.get('time'),
                'total_aircrafts': len(aircrafts),
                'aircrafts': aircrafts
            }
        return None
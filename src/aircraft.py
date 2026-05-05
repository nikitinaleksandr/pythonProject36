from datetime import datetime
from typing import List, Optional, Union

class Aircraft:
    """
    Класс, представляющий воздушное судно с его текущими параметрами.

    Содержит все основные данные о самолёте, получаемые из OpenSky API.
    """

    def __init__(
        self,
        icao24: str,
        callsign: Optional[str] = None,
        origin_country: Optional[str] = None,
        last_contact: Optional[int] = None,
        longitude: Optional[float] = None,
        latitude: Optional[float] = None,
        baro_altitude: Optional[float] = None,
        on_ground: bool = False,
        velocity: Optional[float] = None,
        heading: Optional[float] = None,
        vertical_rate: Optional[float] = None,
        sensors: Optional[List[int]] = None,
        geo_altitude: Optional[float] = None,
        squawk: Optional[str] = None,
        spi: bool = False,
        position_source: Optional[int] = None
    ):
        """
        Инициализация объекта Aircraft.

        Args:
            icao24 (str): ICAO 24‑bit address (уникальный идентификатор).
            callsign (Optional[str]): Позывной воздушного судна.
            origin_country (Optional[str]): Страна происхождения.
            last_contact (Optional[int]): UNIX‑timestamp последнего контакта.
            longitude (Optional[float]): Долгота (в градусах).
            latitude (Optional[float]): Широта (в градусах).
            baro_altitude (Optional[float]): Барометрическая высота (в метрах).
            on_ground (bool): Флаг — находится ли на земле.
            velocity (Optional[float]): Скорость (в м/с).
            heading (Optional[float]): Курс (в градусах, 0–360).
            vertical_rate (Optional[float]): Вертикальная скорость (в м/с).
            sensors (Optional[List[int]]): Список ID датчиков, предоставивших данные.
            geo_altitude (Optional[float]): Геопотенциальная высота (в метрах).
            squawk (Optional[str]): Код Squawk (транспондера).
            spi (bool): Специальный индикатор положения (SPI).
            position_source (Optional[int]): Источник данных о позиции.
        """
        self.icao24 = icao24
        self.callsign = callsign
        self.origin_country = origin_country
        self.last_contact = last_contact
        self.longitude = longitude
        self.latitude = latitude
        self.baro_altitude = baro_altitude
        self.on_ground = on_ground
        self.velocity = velocity
        self.heading = heading
        self.vertical_rate = vertical_rate
        self.sensors = sensors or []
        self.geo_altitude = geo_altitude
        self.squawk = squawk
        self.spi = spi
        self.position_source = position_source

    def to_dict(self) -> dict:
        """
        Преобразует объект Aircraft в словарь для сериализации.

        Returns:
            dict: Словарь с данными воздушного судна.
        """
        return {
            'icao24': self.icao24,
            'callsign': self.callsign,
            'origin_country': self.origin_country,
            'last_contact': self.last_contact,
            'longitude': self.longitude,
            'latitude': self.latitude,
            'baro_altitude': self.baro_altitude,
            'on_ground': self.on_ground,
            'velocity': self.velocity,
            'heading': self.heading,
            'vertical_rate': self.vertical_rate,
            'sensors': self.sensors,
            'geo_altitude': self.geo_altitude,
            'squawk': self.squawk,
            'spi': self.spi,
            'position_source': self.position_source,
            'last_contact_time': self.get_last_contact_time()
        }

    def get_altitude(self) -> Optional[float]:
        """
        Возвращает текущую высоту полёта.

        Использует барометрическую высоту, если доступна, иначе геопотенциальную.

        Returns:
            Optional[float]: Высота в метрах или None, если данных нет.
        """
        if self.baro_altitude is not None:
            return self.baro_altitude
        return self.geo_altitude

    def get_last_contact_time(self) -> Optional[datetime]:
        """
        Возвращает время последнего контакта как объект datetime.

        Returns:
            Optional[datetime]: Объект datetime или None.
        """
        from src.utils import parse_timestamp
        return parse_timestamp(self.last_contact)

    def is_airborne(self) -> bool:
        """
        Определяет, находится ли воздушное судно в воздухе.

        Судно считается в воздухе, если:
        - не находится на земле (on_ground = False);
        - и/или высота превышает 100 метров.

        Returns:
            bool: True, если судно в воздухе, иначе False.
        """
        from src.utils import is_airborne
        return is_airborne(self.on_ground, self.get_altitude())

    def get_distance_from(self, lat: float, lon: float) -> float:
        """
        Вычисляет расстояние от текущего положения самолёта до заданной точки.

        Args:
            lat (float): Широта точки назначения (в градусах).
            lon (float): Долгота точки назначения (в градусах).

        Returns:
            float: Расстояние в километрах или 0, если координаты недоступны.
        """
        from src.utils import calculate_distance
        if self.latitude is None or self.longitude is None:
            return 0.0
        return calculate_distance(self.latitude, self.longitude, lat, lon)

    def __str__(self) -> str:
        """
        Строковое представление объекта.

        Returns:
            str: Краткое описание самолёта.
        """
        callsign = self.callsign or "N/A"
        altitude = self.get_altitude() or 0
        country = self.origin_country or "Unknown"
        return f"Aircraft({self.icao24}, {callsign}, {country}, {altitude:.0f} m)"

    def __repr__(self) -> str:
        """
        Детальное строковое представление объекта для отладки.

        Returns:
            str: Полное описание самолёта с основными параметрами.
        """
        return (f"Aircraft(icao24='{self.icao24}', "
                f"callsign='{self.callsign}', "
                f"country='{self.origin_country}', "
                f"altitude={self.get_altitude()}, "
                f"on_ground={self.on_ground})")
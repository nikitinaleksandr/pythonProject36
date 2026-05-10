import re
from datetime import datetime, timezone
from typing import Optional, Union, Any


def validate_icao24(icao24: str) -> bool:
    """
    Проверяет корректность ICAO24‑идентификатора.


    ICAO24 должен:
    - содержать ровно 6 шестнадцатеричных символов;
    - быть строкой.

    Args:
        icao24 (str): ICAO24‑идентификатор для проверки.

    Returns:
        bool: True, если идентификатор корректен, иначе False.
    """
    if not isinstance(icao24, str):
        return False
    return bool(re.fullmatch(r'[0-9A-Fa-f]{6}', icao24))



def format_altitude(altitude: Optional[Union[int, float]]) -> str:
    """
    Форматирует значение высоты в читаемый вид.

    Args:
        altitude (Optional[Union[int, float]]): Высота в метрах или None.
    Returns:
        str: Отформатированная строка (например, '10 500 м' или 'N/A').
    """
    if altitude is None:
        return 'N/A'
    return f'{altitude:,.0f} м'


def format_velocity(velocity: Optional[Union[int, float]]) -> str:
    """
    Форматирует скорость в читаемый вид (м/с → км/ч).

    Args:
        velocity (Optional[Union[int, float]]): Скорость в м/с или None.
    Returns:
        str: Отформатированная строка (например, '850 км/ч' или 'N/A').
    """
    if velocity is None:
        return 'N/A'
    kmh = velocity * 3.6
    return f'{kmh:.0f} км/ч'

def format_coordinates(lat: Optional[float], lon: Optional[float]) -> str:
    """
    Форматирует географические координаты в читаемый вид.

    Args:
        lat (Optional[float]): Широта или None.
        lon (Optional[float]): Долгота или None.
    Returns:
        str: Отформатированная строка (например, '55.7558° N, 37.6173° E' или 'N/A').
    """
    if lat is None or lon is None:
        return 'N/A'

    lat_dir = 'N' if lat >= 0 else 'S'
    lon_dir = 'E' if lon >= 0 else 'W'

    return f'{abs(lat):.4f}° {lat_dir}, {abs(lon):.4f}° {lon_dir}'

def is_airborne(on_ground: Optional[bool], altitude: Optional[Union[int, float]]) -> bool:
    """
    Определяет, находится ли воздушное судно в воздухе.

    Судно считается в воздухе, если:
    - on_ground = False;
    - и/или высота > 100 м.

    Args:
        on_ground (Optional[bool]): Флаг «на земле» или None.
        altitude (Optional[Union[int, float]]): Высота в метрах или None.
    Returns:
        bool: True, если судно в воздухе, иначе False.
    """
    if on_ground is False:
        return True
    if altitude and altitude > 100:
        return True
    return False

def parse_timestamp(timestamp: Optional[int]) -> Optional[datetime]:
    """
    Преобразует UNIX‑timestamp в объект datetime с часовым поясом UTC.

    Args:
        timestamp (Optional[int]): UNIX‑timestamp (секунды с 1970‑01‑01) или None.
    Returns:
        Optional[datetime]: Объект datetime или None.
    """
    if timestamp is None:
        return None
    try:
        return datetime.fromtimestamp(timestamp, tz=timezone.utc)
    except (OSError, OverflowError, ValueError):
        return None

def format_last_contact(last_contact: Optional[int]) -> str:
    """
    Форматирует время последнего контакта в читаемый вид.

    Args:
        last_contact (Optional[int]): UNIX‑timestamp или None.
    Returns:
        str: Отформатированная дата и время или 'N/A'.
    """
    dt = parse_timestamp(last_contact)
    if dt is None:
        return 'N/A'
    return dt.strftime('%Y-%m-%d %H:%M:%S UTC')


def normalize_country_name(country: Optional[str]) -> str:
    """
    Нормализует название страны (удаляет пробелы, приводит к единому регистру).

    Args:
        country (Optional[str]): Название страны или None.
    Returns:
        str: Нормализованное название или 'Unknown'.
    """
    if not country:
        return 'Unknown'
    return country.strip().title()

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Вычисляет расстояние между двумя точками на сфере (приближённо для Земли).

    Использует формулу гаверсинусов. Координаты должны быть в градусах.

    Args:
        lat1, lon1 (float): Координаты первой точки (широта, долгота).
        lat2, lon2 (float): Координаты второй точки (широта, долгота).
    Returns:
        float: Расстояние в километрах.
    """
    from math import radians, sin, cos, sqrt, asin

    # Радиус Земли в км
    R = 6371.0

    # Переводим градусы в радианы
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = sin(dlat / 2)**2 + cos(lat1) * cos(lat2) * sin(dlon / 2)**2
    c = 2 * asin(sqrt(a))

    distance = R * c
    return distance

def safe_get(data: dict, key: str, default: Any = None) -> Any:
    """
    Безопасно получает значение из словаря по ключу.

    Args:
        data (dict): Словарь для поиска.
        key (str): Ключ.
        default (Any): Значение по умолчанию.
    Returns:
        Any: Значение по ключу или default, если ключа нет.
    """
    return data.get(key, default)
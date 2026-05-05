import json
import os
from typing import List, Dict, Any, Optional
from src.aircraft import Aircraft
from src.file_storage_base import FileStorageBase
from datetime import datetime


class JSONStorage(FileStorageBase):
    """
    Класс для хранения данных о воздушных судах в формате JSON.

    Реализует интерфейс FileStorageBase для работы с JSON‑файлами.
    """

    def __init__(self, filename: str):
        """
        Инициализация хранилища JSON.

        Args:
            filename (str): Имя JSON‑файла для хранения данных.
        """
        self.filename = filename
        if not self.filename.endswith('.json'):
            self.filename += '.json'

    def save(self, aircrafts: List[Aircraft]) -> bool:
        """
        Сохраняет список самолётов в JSON‑файл.

        Args:
            aircrafts (List[Aircraft]): Список объектов Aircraft для сохранения.

        Returns:
            bool: True при успешном сохранении, False при ошибке.
        """
        if not self._validate_aircraft_list(aircrafts):
            return False

        try:
            # Преобразуем объекты Aircraft в словари
            data_to_save = [aircraft.to_dict() for aircraft in aircrafts]

            # Сохраняем в JSON с отступами для читаемости
            with open(self.filename, 'w', encoding='utf-8') as jsonfile:
                json.dump(
                    data_to_save,
                    jsonfile,
                    ensure_ascii=False,
                    indent=2,
                    default=self._json_serializer
                )

            print(self._format_status_message('save', True, len(aircrafts)))
            return True

        except Exception as e:
            print(self._format_status_message('save', False))
            print(f"❌ Детальная ошибка: {e}")
            return False

    def load(self) -> List[Aircraft]:
        """
        Загружает данные о самолётах из JSON‑файла.

        Returns:
            List[Aircraft]: Список объектов Aircraft.
        """
        aircrafts = []
        if not self.exists():
            print(self._format_status_message('load', False))
            print(f"⚠️  Файл {self.filename} не найден")
            return aircrafts

        try:
            with open(self.filename, 'r', encoding='utf-8') as jsonfile:
                data = json.load(jsonfile)

            if not isinstance(data, list):
                print("❌ Ошибка: JSON‑файл должен содержать массив объектов")
                return aircrafts

            for item in data:
                # Восстанавливаем сложные поля
                sensors = item.get('sensors', [])
                if isinstance(sensors, str):
                    # Если sensors был сохранён как строка (редкий случай)
                    sensors = [int(x) for x in sensors.split(';') if x.strip().isdigit()]

                last_contact_time = item.get('last_contact_time')
                if last_contact_time:
                    try:
                        item['last_contact_time'] = datetime.fromisoformat(last_contact_time)
                    except ValueError:
                        item['last_contact_time'] = None

                # Создаём объект Aircraft
                aircraft = Aircraft(
                    icao24=item['icao24'],
                    callsign=item.get('callsign'),
                    origin_country=item.get('origin_country'),
                    last_contact=item.get('last_contact'),
                    longitude=item.get('longitude'),
                    latitude=item.get('latitude'),
                    baro_altitude=item.get('baro_altitude'),
                    on_ground=item.get('on_ground', False),
                    velocity=item.get('velocity'),
                    heading=item.get('heading'),
                    vertical_rate=item.get('vertical_rate'),
                    sensors=sensors,
                    geo_altitude=item.get('geo_altitude'),
                    squawk=item.get('squawk'),
                    spi=item.get('spi', False),
                    position_source=item.get('position_source')
                )
                aircrafts.append(aircraft)

            print(self._format_status_message('load', True, len(aircrafts)))
            return aircrafts

        except json.JSONDecodeError as e:
            print(self._format_status_message('load', False))
            print(f"❌ Ошибка парсинга JSON: {e}")
            return []
        except Exception as e:
            print(self._format_status_message('load', False))
            print(f"❌ Неожиданная ошибка: {e}")
            return []

    def clear(self) -> bool:
        """
        Очищает JSON‑файл (создаёт пустой массив).

        Returns:
            bool: True при успехе, False при ошибке.
        """
        try:
            with open(self.filename, 'w', encoding='utf-8') as jsonfile:
                json.dump([], jsonfile, ensure_ascii=False, indent=2)
            print(self._format_status_message('clear', True))
            return True
        except Exception as e:
            print(self._format_status_message('clear', False))
            print(f"❌ Ошибка при очистке файла: {e}")
            return False

    def exists(self) -> bool:
        """
        Проверяет существование JSON‑файла.

        Returns:
            bool: True, если файл существует, иначе False.
        """
        return os.path.isfile(self.filename)

    def get_file_size(self) -> int:
        """
        Возвращает размер JSON‑файла в байтах.

        Returns:
            int: Размер файла в байтах или 0, если файла нет.
        """
        if self.exists():
            return os.path.getsize(self.filename)
        return 0

    @staticmethod
    def _json_serializer(obj: Any) -> Any:
        """
        Кастомный сериализатор для объектов, которые не сериализуются по умолчанию.

        Args:
            obj (Any): Объект для сериализации.

        Returns:
            Any: Сериализованное представление объекта.
        """
        if hasattr(obj, 'isoformat'):
            return obj.isoformat()
        raise TypeError(f"Объект типа {type(obj)} не сериализуется в JSON")
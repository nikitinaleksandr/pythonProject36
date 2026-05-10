import csv
import os
from typing import List, Dict, Any, Optional
from src.aircraft import Aircraft
from datetime import datetime  # Импорт на уровне модуля


class CSVStorage:
    """
    Класс для хранения данных о воздушных судах в формате CSV.

    Реализует интерфейс работы с данными через методы save() и load().
    """

    def __init__(self, filename: str):
        """
        Инициализация хранилища CSV.

        Args:
            filename (str): Имя CSV‑файла для хранения данных.
        """
        self.filename = filename
        # Определяем поля для CSV на основе атрибутов Aircraft
        self.fieldnames = [
            'icao24', 'callsign', 'origin_country', 'last_contact',
            'longitude', 'latitude', 'baro_altitude', 'on_ground',
            'velocity', 'heading', 'vertical_rate', 'sensors',
            'geo_altitude', 'squawk', 'spi', 'position_source',
            'altitude', 'is_airborne', 'last_contact_time'
        ]

    def save(self, aircrafts: List[Aircraft]) -> bool:
        """
        Сохраняет список самолётов в CSV‑файл.
        """
        try:
            data_to_save = [aircraft.to_dict() for aircraft in aircrafts]

            with open(self.filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.fieldnames)
                writer.writeheader()

                for row in data_to_save:
                    # Обрабатываем sensors (список -> строка)
                    if isinstance(row.get('sensors'), list):
                        row['sensors'] = ';'.join(map(str, row['sensors']))

                    # Обрабатываем datetime
                    if row.get('last_contact_time'):
                        row['last_contact_time'] = row['last_contact_time'].isoformat()

                    writer.writerow(row)

            print(f"✅ Данные успешно сохранены в {self.filename} ({len(aircrafts)} записей)")
            return True

        except Exception as e:
            print(f"❌ Ошибка при сохранении в CSV: {e}")
            return False

    def load(self) -> List[Aircraft]:
        """
        Загружает данные о самолётах из CSV‑файла.
        """

        def safe_int(value: Optional[str]) -> Optional[int]:
            if not value or not value.strip():
                return None
            try:
                return int(value)
            except ValueError:
                return None

        def safe_float(value: Optional[str]) -> Optional[float]:
            if not value or not value.strip():
                return None
            try:
                return float(value)
            except ValueError:
                return None

        aircrafts = []
        if not os.path.isfile(self.filename):
            print(f"⚠️ Файл {self.filename} не найден.")
            return aircrafts

        try:
            with open(self.filename, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)

                for row in reader:
                    # Восстанавливаем sensors
                    if row['sensors']:
                        try:
                            row['sensors'] = [int(x) for x in row['sensors'].split(';') if x.strip().isdigit()]
                        except (ValueError, AttributeError):
                            row['sensors'] = []
                    else:
                        row['sensors'] = []

                    # Восстанавливаем datetime
                    if row['last_contact_time']:
                        try:
                            row['last_contact_time'] = datetime.fromisoformat(row['last_contact_time'])
                        except ValueError:
                            row['last_contact_time'] = None
                    else:
                        row['last_contact_time'] = None

                    # Преобразуем булевы поля
                    row['on_ground'] = row['on_ground'].lower() == 'true' if row['on_ground'] else False
                    row['spi'] = row['spi'].lower() == 'true' if row['spi'] else False
                    row['is_airborne'] = row['is_airborne'].lower() == 'true' if row['is_airborne'] else False

                    # Создаём объект Aircraft
                    aircraft = Aircraft(
                        icao24=row['icao24'],
                        callsign=row['callsign'],
                        origin_country=row['origin_country'],
                        last_contact=safe_int(row['last_contact']),
                        longitude=safe_float(row['longitude']),
                        latitude=safe_float(row['latitude']),
                        baro_altitude=safe_float(row['baro_altitude']),
                        on_ground=row['on_ground'],
                        velocity=safe_float(row['velocity']),
                        heading=safe_float(row['heading']),
                        vertical_rate=safe_float(row['vertical_rate']),
                        sensors=row['sensors'],
                        geo_altitude=safe_float(row['geo_altitude']),
                        squawk=row['squawk'],
                        spi=row['spi'],
                        position_source=safe_int(row['position_source'])
                    )
                    aircrafts.append(aircraft)

            print(f"✅ Данные успешно загружены из {self.filename} ({len(aircrafts)} записей)")
            return aircrafts

        except Exception as e:
            print(f"❌ Ошибка при загрузке из CSV: {e}")
            return []

    def clear(self) -> bool:
        """
        Очищает CSV‑файл (создаёт пустой файл с заголовком).
        """
        try:
            with open(self.filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=self.fieldnames)
                writer.writeheader()
            print(f"🗑️ Файл {self.filename} очищен")
            return True
        except Exception as e:
            print(f"❌ Ошибка при очистке файла: {e}")
            return False
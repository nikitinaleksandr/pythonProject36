import unittest
import os
import csv
from datetime import datetime
from unittest.mock import patch, mock_open
from src.aircraft import Aircraft
from src.csv_storage import CSVStorage  # убедитесь в правильности пути импорта

class TestCSVStorage(unittest.TestCase):
    def setUp(self):
        self.filename = 'test_aircrafts.csv'
        self.storage = CSVStorage(self.filename)
        self.test_aircraft = Aircraft(
            icao24="ABC123",
            callsign="TEST123",
            origin_country="RU",
            last_contact=1672531199,
            longitude=37.6176,
            latitude=55.7558,
            baro_altitude=10000,
            on_ground=False,
            velocity=500,
            heading=270,
            vertical_rate=0,
            sensors=[1, 2, 3],
            geo_altitude=10100,
            squawk="1234",
            spi=True,
            position_source=1
        )

    def tearDown(self):
        # Удаляем тестовый файл после тестов, если он существует
        if os.path.exists(self.filename):
            os.remove(self.filename)

    def test_save_success(self):
        """Тест: успешное сохранение данных в CSV."""
        aircrafts = [self.test_aircraft]
        result = self.storage.save(aircrafts)
        self.assertTrue(result)
        # Проверяем, что файл создан
        self.assertTrue(os.path.exists(self.filename))
        # Проверяем содержимое файла
        with open(self.filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertEqual(len(rows), 1)
            row = rows[0]
            self.assertEqual(row['icao24'], 'ABC123')
            self.assertEqual(row['sensors'], '1;2;3')

    def test_save_with_empty_list(self):
        """Тест: сохранение пустого списка."""
        result = self.storage.save([])
        self.assertTrue(result)
        with open(self.filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            # Должен быть только заголовок
            self.assertEqual(list(reader), [])

    def test_save_file_write_error(self):
        """Тест: ошибка записи файла."""
        with patch('builtins.open', mock_open(), create=True) as mock_file:
            mock_file.side_effect = IOError('Permission denied')
            result = self.storage.save([self.test_aircraft])
            self.assertFalse(result)

    def test_load_success(self):
        """Тест: успешная загрузка данных из CSV."""
        # Сначала сохраняем тестовые данные
        self.storage.save([self.test_aircraft])
        # Загружаем их обратно
        loaded_aircrafts = self.storage.load()
        self.assertEqual(len(loaded_aircrafts), 1)
        loaded = loaded_aircrafts[0]
        # Проверяем основные поля
        self.assertEqual(loaded.icao24, 'ABC123')
        self.assertEqual(loaded.callsign, 'TEST123')
        self.assertEqual(loaded.origin_country, 'RU')
        self.assertEqual(loaded.last_contact, 1672531199)
        self.assertAlmostEqual(loaded.longitude, 37.6176)
        self.assertAlmostEqual(loaded.latitude, 55.7558)
        self.assertEqual(loaded.sensors, [1, 2, 3])
        self.assertTrue(loaded.spi)

    def test_load_file_not_found(self):
        """Тест: файл не найден при загрузке."""
        storage = CSVStorage('nonexistent.csv')
        result = storage.load()
        self.assertEqual(result, [])

    def test_load_with_invalid_data(self):
        """Тест: загрузка с некорректными данными в CSV."""
        # Создаём CSV с некорректными данными
        with open(self.filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.storage.fieldnames)
            # Некорректные данные: строка вместо числа, пустой sensors
            writer.writerow([
                'INVALID', 'CALL', 'US', 'not_a_number',
                'invalid_long', 'invalid_lat', 'invalid_alt', 'true',
                'invalid_vel', 'invalid_head', 'invalid_rate', '',
                'invalid_geo', '7700', 'false', 'invalid_pos',
                '', '', ''
            ])
        loaded = self.storage.load()
        # Должен вернуть пустой список из-за ошибок парсинга
        self.assertEqual(loaded, [])

    def test_load_with_partial_data(self):
        """Тест: загрузка CSV с неполными данными."""
        # Создаём файл с неполными данными (некоторые поля пустые)
        with open(self.filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=self.storage.fieldnames)
            writer.writeheader()
            writer.writerow({
                'icao24': 'XYZ789',
                'callsign': '',
                'origin_country': 'DE',
                'last_contact': '',
                'longitude': '',
                'latitude': '',
                'baro_altitude': '',
                'on_ground': 'false',
                'velocity': '',
                'heading': '',
                'vertical_rate': '',
                'sensors': '',
                'geo_altitude': '',
                'squawk': '',
                'spi': 'false',
                'position_source': '',
                'altitude': '',
                'is_airborne': '',
                'last_contact_time': ''
            })
        loaded = self.storage.load()
        self.assertEqual(len(loaded), 1)
        aircraft = loaded[0]
        self.assertEqual(aircraft.icao24, 'XYZ789')
        self.assertEqual(aircraft.origin_country, 'DE')
        self.assertFalse(aircraft.on_ground)
        self.assertFalse(aircraft.spi)
        # Остальные поля должны быть None или пустыми
        self.assertIsNone(aircraft.last_contact)
        self.assertIsNone(aircraft.longitude)
        self.assertIsNone(aircraft.latitude)

    def test_clear_success(self):
        """Тест: успешная очистка файла."""
        # Сначала создаём файл с данными
        self.storage.save([self.test_aircraft])
        result = self.storage.clear()
        self.assertTrue(result)
        # Файл должен существовать, но содержать только заголовок
        with open(self.filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            self.assertEqual(list(reader), [])  # Только заголовок, данных нет

    def test_clear_file_error(self):
        """Тест: ошибка при очистке файла."""
        with patch('builtins.open', mock_open(), create=True) as mock_file:
            mock_file.side_effect = PermissionError('Access denied')
            result = self.storage.clear()
            self.assertFalse(result)

    def test_init_with_custom_filename(self):
        """Тест: инициализация с кастомным именем файла."""
        custom_storage = CSVStorage('custom_name.csv')
        self.assertEqual(custom_storage.filename, 'custom_name.csv')
        self.assertEqual(len(custom_storage.fieldnames), 18)  # 18 полей

if __name__ == '__main__':
    unittest.main()
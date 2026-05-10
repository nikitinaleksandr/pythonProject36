import unittest
import os
import tempfile
import json
from datetime import datetime
from src.aircraft import Aircraft
from src.json_storage import JSONStorage  # проверьте правильность пути импорта

class TestJSONStorage(unittest.TestCase):
    def setUp(self):
        # Создаём временный каталог для тестов
        self.temp_dir = tempfile.TemporaryDirectory()
        self.filename = os.path.join(self.temp_dir.name, 'test_aircrafts.json')
        self.storage = JSONStorage(self.filename)

        # Тестовый объект Aircraft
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
            position_source=1,
            last_contact_time=datetime(2023, 1, 1, 12, 0, 0)
        )

    def tearDown(self):
        # Удаляем временный каталог после тестов
        self.temp_dir.cleanup()

    def test_init_adds_json_extension(self):
        """Тест: конструктор добавляет расширение .json, если его нет."""
        storage = JSONStorage("testfile")
        self.assertEqual(storage.filename, "testfile.json")

    def test_save_success(self):
        """Тест: успешное сохранение данных в JSON‑файл."""
        aircrafts = [self.test_aircraft]

        with unittest.mock.patch('builtins.print') as mock_print:
            result = self.storage.save(aircrafts)
            self.assertTrue(result)
            mock_print.assert_called_with("✅ Сохранение (1 записей)")

        # Проверяем, что файл создан и содержит данные
        self.assertTrue(os.path.isfile(self.filename))
        with open(self.filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['icao24'], "ABC123")

    def test_save_invalid_list(self):
        """Тест: сохранение некорректного списка (не список)."""
        with unittest.mock.patch('builtins.print') as mock_print:
            result = self.storage.save("not a list")
            self.assertFalse(result)
            # Ожидаем сообщение об ошибке валидации
            mock_print.assert_any_call("❌ Ошибка: ожидался список объектов Aircraft")

    def test_load_success(self):
        """Тест: успешная загрузка данных из JSON‑файла."""
        # Сначала сохраняем данные
        self.storage.save([self.test_aircraft])

        with unittest.mock.patch('builtins.print') as mock_print:
            loaded_aircrafts = self.storage.load()
            self.assertEqual(len(loaded_aircrafts), 1)
            self.assertEqual(loaded_aircrafts[0].icao24, "ABC123")
            mock_print.assert_called_with("✅ Загрузка (1 записей)")

    def test_load_file_not_found(self):
        """Тест: файл не найден при загрузке."""
        with unittest.mock.patch('builtins.print') as mock_print:
            aircrafts = self.storage.load()
            self.assertEqual(len(aircrafts), 0)
            mock_print.assert_any_call(f"⚠️  Файл {self.filename} не найден")

    def test_load_invalid_json(self):
        """Тест: ошибка парсинга JSON (некорректный формат)."""
        # Создаём файл с некорректным JSON
        with open(self.filename, 'w', encoding='utf-8') as f:
            f.write("некорректный json {")

        with unittest.mock.patch('builtins.print') as mock_print:
            aircrafts = self.storage.load()
            self.assertEqual(len(aircrafts), 0)
            mock_print.assert_any_call("❌ Ошибка парсинга JSON:")

    def test_clear_success(self):
        """Тест: успешная очистка файла (создание пустого массива)."""
        # Сначала сохраняем какие‑то данные
        self.storage.save([self.test_aircraft])

        with unittest.mock.patch('builtins.print') as mock_print:
            result = self.storage.clear()
            self.assertTrue(result)
            mock_print.assert_called_with("🗑️ Очистка")

        # Проверяем, что файл существует и содержит пустой массив
        with open(self.filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data, [])

    def test_exists_file_exists(self):
        """Тест: проверка существования файла (файл существует)."""
        # Создаём пустой файл
        open(self.filename, 'w').close()
        result = self.storage.exists()
        self.assertTrue(result)

    def test_exists_file_not_exists(self):
        """Тест: проверка существования файла (файла нет)."""
        result = self.storage.exists()
        self.assertFalse(result)

    def test_get_file_size_existing_file(self):
        """Тест: получение размера существующего файла."""
        # Сохраняем данные, чтобы файл имел размер
        self.storage.save([self.test_aircraft])
        size = self.storage.get_file_size()
        self.assertGreater(size, 0)

    def test_get_file_size_nonexistent_file(self):
        """Тест: получение размера несуществующего файла."""
        size = self.storage.get_file_size()
        self.assertEqual(size, 0)

    def test_json_serializer_datetime(self):
        """Тест: сериализация объекта datetime через _json_serializer."""
        dt = datetime(2023, 1, 1, 12, 0, 0)
        serialized = JSONStorage._json_serializer(dt)
        self.assertEqual(serialized, "2023-01-01T12:00:00")

    def test_json_serializer_unsupported_type(self):
        """Тест: попытка сериализации неподдерживаемого типа."""
        with self.assertRaises(TypeError):
            JSONStorage._json_serializer(set([1, 2, 3]))

if __name__ == '__main__':
    unittest.main()
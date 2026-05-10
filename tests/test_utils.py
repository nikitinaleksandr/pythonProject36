import unittest
from unittest.mock import patch
from datetime import datetime, timezone
import math

# Импортируем ваши функции (замените путь, если нужно)
from src.utils import (validate_icao24, format_altitude, format_velocity,
                        format_coordinates, is_airborne, parse_timestamp,
                        format_last_contact, normalize_country_name,
                        calculate_distance, safe_get)

class TestUtilityFunctions(unittest.TestCase):

    def test_validate_icao24(self):
        self.assertTrue(validate_icao24("123ABC"))
        self.assertTrue(validate_icao24("abc123"))
        self.assertFalse(validate_icao24("123AB"))  # меньше 6 символов
        self.assertFalse(validate_icao24("123ABG"))  # недопустимый символ
        self.assertFalse(validate_icao24(123456))  # не строка
        self.assertFalse(validate_icao24(""))  # пустая строка

    def test_format_altitude(self):
        self.assertEqual(format_altitude(10500), "10 500 м")
        self.assertEqual(format_altitude(0), "0 м")
        self.assertEqual(format_altitude(None), "N/A")
        self.assertEqual(format_altitude(1050.5), "1 051 м")  # округление

    def test_format_velocity(self):
        self.assertEqual(format_velocity(236.1), "850 км/ч")  # 236.1 * 3.6 ≈ 850
        self.assertEqual(format_velocity(0), "0 км/ч")
        self.assertEqual(format_velocity(None), "N/A")

    def test_format_coordinates(self):
        self.assertEqual(format_coordinates(55.7558, 37.6173), "55.7558° N, 37.6173° E")
        self.assertEqual(format_coordinates(-55.7558, -37.6173), "55.7558° S, 37.6173° W")
        self.assertEqual(format_coordinates(None, 37.6173), "N/A")
        self.assertEqual(format_coordinates(55.7558, None), "N/A")

    def test_is_airborne(self):
        self.assertTrue(is_airborne(False, 50))  # on_ground = False
        self.assertTrue(is_airborne(None, 150))  # высота > 100
        self.assertFalse(is_airborne(True, 50))  # on_ground = True и высота < 100
        self.assertFalse(is_airborne(None, 50))  # высота < 100

    def test_parse_timestamp(self):
        timestamp = 1672531199
        dt = parse_timestamp(timestamp)
        expected = datetime(2023, 1, 1, 12, 39, 59, tzinfo=timezone.utc)
        self.assertEqual(dt, expected)
        self.assertIsNone(parse_timestamp(None))
        self.assertIsNone(parse_timestamp("invalid"))  # строка вместо int

    def test_format_last_contact(self):
        timestamp = 1672531199
        formatted = format_last_contact(timestamp)
        self.assertEqual(formatted, "2023-01-01 12:39:59 UTC")
        self.assertEqual(format_last_contact(None), "N/A")

    def test_normalize_country_name(self):
        self.assertEqual(normalize_country_name("russia"), "Russia")
        self.assertEqual(normalize_country_name("  usa  "), "Usa")
        self.assertEqual(normalize_country_name(""), "Unknown")
        self.assertEqual(normalize_country_name(None), "Unknown")

    def test_calculate_distance(self):
        # Москва -> Санкт-Петербург (приблизительно)
        lat1, lon1 = 55.7558, 37.6173
        lat2, lon2 = 59.9343, 30.3351
        distance = calculate_distance(lat1, lon1, lat2, lon2)
        self.assertAlmostEqual(distance, 635, delta=10)  # с погрешностью

        # Точки совпадают
        self.assertAlmostEqual(calculate_distance(55.7558, 37.6173, 55.7558, 37.6173), 0)

    def test_safe_get(self):
        data = {"key": "value", "number": 42}
        self.assertEqual(safe_get(data, "key"), "value")
        self.assertEqual(safe_get(data, "missing"), None)
        self.assertEqual(safe_get(data, "missing", "default"), "default")
        self.assertEqual(safe_get({}, "key", "default"), "default")


if __name__ == '__main__':
    unittest.main()

import unittest
from datetime import datetime
from typing import Optional
from src.aircraft import Aircraft

# Для имитации зависимостей из src.utils (чтобы тесты не падали из-за отсутствия этих файлов)
class MockUtils:
    @staticmethod
    def parse_timestamp(timestamp: Optional[int]) -> Optional[datetime]:
        if timestamp is None:
            return None
        return datetime.fromtimestamp(timestamp)

    @staticmethod
    def is_airborne(on_ground: bool, altitude: Optional[float]) -> bool:
        if on_ground:
            return False
        return altitude is not None and altitude > 100

    @staticmethod
    def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        # Простая эмуляция (в реальности используется формула гаверсинусов)
        # Здесь просто пример, чтобы тест проходил
        return abs(lat1 - lat2) + abs(lon1 - lon2)


class TestAircraft(unittest.TestCase):

    def setUp(self):
        # Подменяем импорты из utils нашими моками
        Aircraft.get_last_contact_time.__globals__['parse_timestamp'] = MockUtils.parse_timestamp
        Aircraft.is_airborne.__globals__['is_airborne'] = MockUtils.is_airborne
        Aircraft.get_distance_from.__globals__['calculate_distance'] = MockUtils.calculate_distance

    def test_init_with_all_params(self):
        """Тест: инициализация со всеми параметрами."""
        aircraft = Aircraft(
            icao24="TEST123",
            callsign="FLT1",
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
        self.assertEqual(aircraft.icao24, "TEST123")
        self.assertEqual(aircraft.sensors, [1, 2, 3])

    def test_init_with_optional_none(self):
        """Тест: инициализация с пустыми (None) опциональными полями."""
        aircraft = Aircraft(icao24="EMPTY123")
        self.assertIsNone(aircraft.callsign)
        self.assertIsNone(aircraft.last_contact)
        self.assertIsNone(aircraft.longitude)
        self.assertIsNone(aircraft.velocity)
        self.assertFalse(aircraft.on_ground)  # по умолчанию False
        self.assertFalse(aircraft.spi)  # по умолчанию False
        self.assertEqual(aircraft.sensors, [])  # по умолчанию пустой список

    def test_to_dict(self):
        """Тест: преобразование в словарь (to_dict)."""
        aircraft = Aircraft(
            icao24="DICT123",
            callsign="DICTFLT",
            last_contact=1672531199,
            sensors=[99, 100]
        )
        data = aircraft.to_dict()
        self.assertIn('icao24', data)
        self.assertIn('last_contact_time', data)  # должно добавиться
        self.assertEqual(data['sensors'], [99, 100])

    def test_get_altitude(self):
        """Тест: приоритет барометрической высоты над геопотенциальной."""
        aircraft = Aircraft(
            icao24="ALT123",
            baro_altitude=10000,
            geo_altitude=10100
        )
        self.assertEqual(aircraft.get_altitude(), 10000)  # берем baro

        aircraft2 = Aircraft(icao24="ALT456", geo_altitude=5000)
        self.assertEqual(aircraft2.get_altitude(), 5000)  # берем geo, т.к. baro None

        aircraft3 = Aircraft(icao24="ALT789")
        self.assertIsNone(aircraft3.get_altitude())  # оба None

    def test_is_airborne(self):
        """Тест: логика определения нахождения в воздухе."""
        # На земле
        on_ground = Aircraft(icao24="GROUND", on_ground=True, baro_altitude=15000)
        self.assertFalse(on_ground.is_airborne())

        # В воздухе (не на земле и высота > 100)
        airborne = Aircraft(icao24="FLY", on_ground=False, baro_altitude=15000)
        self.assertTrue(airborne.is_airborne())

        # На малой высоте
        low = Aircraft(icao24="LOW", on_ground=False, baro_altitude=50)
        self.assertFalse(low.is_airborne())

    def test_get_distance_from(self):
        """Тест: расчет расстояния."""
        aircraft = Aircraft(icao24="DIS123", latitude=55.7, longitude=37.6)
        distance = aircraft.get_distance_from(55.8, 37.7)
        self.assertGreater(distance, 0)

        # Если координаты отсутствуют
        no_coords = Aircraft(icao24="NOCOORDS")
        self.assertEqual(no_coords.get_distance_from(55.8, 37.7), 0.0)

    def test_str_repr(self):
        """Тест: строковые представления."""
        aircraft = Aircraft(icao24="STR123", callsign="TESTFLT", origin_country="US", baro_altitude=10000)
        str_repr = str(aircraft)
        self.assertIn("TESTFLT", str_repr)
        self.assertIn("10000", str_repr)

        repr_repr = repr(aircraft)
        self.assertIn("icao24", repr_repr)
        self.assertIn("callsign", repr_repr)


if __name__ == '__main__':
    unittest.main()
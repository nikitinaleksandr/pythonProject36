import unittest
from unittest.mock import MagicMock
from src.aircraft import Aircraft
from src.file_storage_base import FileStorageBase
from src.nominatim_client import NominatimClient
from src.opensky_client import OpenSkyClient
from src.flight_tracker import FlightTracker


class TestFlightTracker(unittest.TestCase):
    def setUp(self):
        # Мокируем зависимости
        self.mock_nominatim = MagicMock(spec=NominatimClient)
        self.mock_opensky = MagicMock(spec=OpenSkyClient)
        self.mock_storage = MagicMock(spec=FileStorageBase)

        # Создаём экземпляр трекера
        self.tracker = FlightTracker(
            nominatim_client=self.mock_nominatim,
            opensky_client=self.mock_opensky,
            storage=self.mock_storage
        )

        # Тестовые объекты Aircraft для использования в тестах
        self.test_aircraft1 = Aircraft(
            icao24='ABC123',
            callsign='TEST123',
            origin_country='RU',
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
            squawk='1234',
            spi=True,
            position_source=1
        )
        self.test_aircraft2 = Aircraft(
            icao24='DEF456',
            callsign='TEST456',
            origin_country='US',
            last_contact=1672531200,
            longitude=-122.4194,
            latitude=37.7749,
            baro_altitude=8000,
            on_ground=True,
            velocity=400,
            heading=90,
            vertical_rate=-5,
            sensors=[4, 5],
            geo_altitude=8100,
            squawk='7700',
            spi=False,
            position_source=2
        )

    def test_get_aircrafts_by_country(self):
        """Тест: фильтрация самолётов по стране."""
        aircraft_ru = Aircraft(icao24='RU1', origin_country='Russia')
        aircraft_us = Aircraft(icao24='US1', origin_country='United States')
        aircraft_de = Aircraft(icao24='DE1', origin_country='Germany')
        self.tracker._aircrafts = [aircraft_ru, aircraft_us, aircraft_de]

        # Поиск по полной стране
        result_russia = self.tracker.get_aircrafts_by_country('Russia')
        self.assertEqual(len(result_russia), 1)
        self.assertEqual(result_russia[0], aircraft_ru)

        # Поиск по частичному совпадению (регистронезависимый)
        result_us = self.tracker.get_aircrafts_by_country('united')
        self.assertEqual(len(result_us), 1)
        self.assertEqual(result_us[0], aircraft_us)

        # Поиск несуществующей страны
        result_empty = self.tracker.get_aircrafts_by_country('France')
        self.assertEqual(len(result_empty), 0)

    def test_get_highest_aircraft(self):
        """Тест: нахождение самого высоко летящего самолёта."""
        low_aircraft = Aircraft(icao24='LOW', baro_altitude=5000, on_ground=False)
        high_aircraft = Aircraft(icao24='HIGH', baro_altitude=15000, on_ground=False)
        grounded = Aircraft(icao24='GROUND', on_ground=True)
        self.tracker._aircrafts = [low_aircraft, high_aircraft, grounded]

        highest = self.tracker.get_highest_aircraft()
        self.assertEqual(highest, high_aircraft)

    def test_get_highest_aircraft_no_airborne(self):
        """Тест: нет самолётов в воздухе."""
        grounded1 = Aircraft(icao24='G1', on_ground=True)
        grounded2 = Aircraft(icao24='G2', on_ground=True)
        self.tracker._aircrafts = [grounded1, grounded2]

        highest = self.tracker.get_highest_aircraft()
        self.assertIsNone(highest)

    def test_get_total_count(self):
        """Тест: получение общего количества самолётов."""
        self.tracker._aircrafts = [self.test_aircraft1, self.test_aircraft2]
        count = self.tracker.get_total_count()
        self.assertEqual(count, 2)

    def test_clear_data(self):
        """Тест: очистка данных."""
        self.tracker._aircrafts = [self.test_aircraft1]
        self.mock_storage.clear.return_value = True

        result = self.tracker.clear_data()
        self.assertTrue(result)
        self.assertEqual(len(self.tracker._aircrafts), 0)
        self.mock_storage.clear.assert_called_once()

    def test_get_summary_stats(self):
        """Тест: сводная статистика."""
        airborne = Aircraft(icao24='AIR', baro_altitude=10000, on_ground=False, origin_country='RU')
        grounded = Aircraft(icao24='GND', on_ground=True, origin_country='US')
        self.tracker._aircrafts = [airborne, grounded]

        stats = self.tracker.get_summary_stats()
        self.assertEqual(stats['total_aircrafts'], 2)
        self.assertEqual(stats['airborne'], 1)
        self.assertEqual(stats['grounded'], 1)
        self.assertEqual(stats['countries_count'], 2)
        self.assertEqual(stats['highest_altitude'], 10000)

    def test_get_summary_stats_empty_data(self):
        """Тест: статистика для пустых данных."""
        stats = self.tracker.get_summary_stats()
        self.assertEqual(stats['total_aircrafts'], 0)
        self.assertEqual(stats['airborne'], 0)
        self.assertEqual(stats['grounded'], 0)
        self.assertEqual(stats['countries_count'], 0)
        self.assertIsNone(stats['highest_altitude'])
        self.assertIsNone(stats['last_update'])

    def test_get_top_n_highest_n_positive(self):
        """Тест: получение топ‑N самолётов при положительном N."""
        high = Aircraft(icao24='HIGH', baro_altitude=15000, on_ground=False)
        medium = Aircraft(icao24='MED', baro_altitude=10000, on_ground=False)
        low = Aircraft(icao24='LOW', baro_altitude=5000, on_ground=False)
        grounded = Aircraft(icao24='GND', on_ground=True)
        self.tracker._aircrafts = [high, medium, low, grounded]

        top_2 = self.tracker.get_top_n_highest(2)
        self.assertEqual(len(top_2), 2)
        self.assertEqual(top_2[0], high)  # Самый высокий
        self.assertEqual(top_2[1], medium)  # Второй по высоте

    def test_get_top_n_highest_n_larger_than_available(self):
        """Тест: N больше, чем доступных самолётов в воздухе."""
        aircraft1 = Aircraft(icao24='A1', baro_altitude=10000, on_ground=False)
        aircraft2 = Aircraft(icao24='A2', baro_altitude=8000, on_ground=False)
        self.tracker._aircrafts = [aircraft1, aircraft2]

        # Запрашиваем топ‑5, но есть только 2 в воздухе
        top_5 = self.tracker.get_top_n_highest(5)
        self.assertEqual(len(top_5), 2)  # Возвращаем все доступные
        self.assertEqual(top_5[0], aircraft1)
        self.assertEqual(top_5[1], aircraft2)

    def test_get_top_n_highest_n_zero(self):
        """Тест: N = 0."""
        self.tracker._aircrafts = [self.test_aircraft1, self.test_aircraft2]
        result = self.tracker.get_top_n_highest(0)
        self.assertEqual(result, [])  # Должен вернуть пустой список

    def test_get_top_n_highest_n_negative(self):
        """Тест: отрицательный N."""
        self.tracker._aircrafts = [self.test_aircraft1, self.test_aircraft2]
        result = self.tracker.get_top_n_highest(-3)
        self.assertEqual(result, [])  # Должен вернуть пустой список

    def test_get_top_n_highest_no_airborne(self):
        """Тест: нет самолётов в воздухе (все на земле)."""
        grounded1 = Aircraft(icao24='G1', on_ground=True)
        grounded2 = Aircraft(icao24='G2', on_ground=True)
        self.tracker._aircrafts = [grounded1, grounded2]

        result = self.tracker.get_top_n_highest(3)
        self.assertEqual(result, [])  # Должен вернуть пустой список

    def test_get_top_n_highest_with_none_altitude(self):
        """Тест: обработка самолётов с None в высоте."""
        high = Aircraft(icao24='HIGH', baro_altitude=12000, on_ground=False)
        none_alt = Aircraft(icao24='NONE', baro_altitude=None, on_ground=False)  # Высота None
        low = Aircraft(icao24='LOW', baro_altitude=6000, on_ground=False)
        self.tracker._aircrafts = [high, none_alt, low]

        top_3 = self.tracker.get_top_n_highest(3)
        self.assertEqual(len(top_3), 3)
        # Самолёт с None должен быть последним
        self.assertEqual(top_3[0], high)
        self.assertEqual(top_3[1], low)
        self.assertEqual(top_3[2], none_alt)

    def test_get_top_n_highest_same_altitudes(self):
        """Тест: несколько самолётов на одинаковой высоте."""
        ac1 = Aircraft(icao24='A1', baro_altitude=10000, on_ground=False)
        ac2 = Aircraft(icao24='A2', baro_altitude=10000, on_ground=False)
        ac3 = Aircraft(icao24='A3', baro_altitude=8000, on_ground=False)
        self.tracker._aircrafts = [ac1, ac2, ac3]

        top_2 = self.tracker.get_top_n_highest(2)
        self.assertEqual(len(top_2), 2)
        # Оба на 10 000 м должны попасть в топ‑2
        self.assertIn(ac1, top_2)
        self.assertIn(ac2, top_2)
        self.assertNotIn(ac3, top_2)


if __name__ == '__main__':
    unittest.main()
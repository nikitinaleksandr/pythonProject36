import unittest
from unittest.mock import patch, MagicMock
from src.opensky_client import OpenSkyClient


class TestOpenSkyClient(unittest.TestCase):
    def setUp(self):
        self.client = OpenSkyClient()

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_aircraft_in_area_success(self, mock_make_request):
        """Тест: успешное получение данных о самолётах в заданной области."""
        # Мокируем ответ API
        mock_response = {
            'time': 1672531199,
            'states': [
                ['ABC123', 'TEST123', 'RU', 1672531199, None, 37.6176, 55.7558, 10000, False, 250, 270, 0, [1, 2, 3], 10100, '1234', False, 1]
            ]
        }
        mock_make_request.return_value = mock_response

        bounding_box = [50.0, 30.0, 60.0, 40.0]
        result = self.client.get_aircraft_in_area(bounding_box)

        self.assertIsNotNone(result)
        self.assertEqual(result['time'], 1672531199)
        self.assertEqual(result['total_aircrafts'], 1)
        aircraft = result['aircrafts']
        self.assertEqual(aircraft['icao24'], 'ABC123')
        self.assertEqual(aircraft['callsign'], 'TEST123')
        self.assertEqual(aircraft['origin_country'], 'RU')

    @patch('builtins.print')
    def test_get_aircraft_in_area_invalid_bbox_length(self, mock_print):
        """Тест: bounding_box с некорректной длиной (не 4 элемента)."""
        result = self.client.get_aircraft_in_area([1, 2, 3])
        self.assertIsNone(result)
        mock_print.assert_called_with(
            "Ошибка: bounding_box должен содержать 4 значения: [lamin, lomin, lamax, lomax]"
        )

    @patch('builtins.print')
    def test_get_aircraft_in_area_invalid_coordinates(self, mock_print):
        """Тест: некорректные координаты в bounding_box."""
        result = self.client.get_aircraft_in_area([91, 0, 92, 1])  # Широта > 90
        self.assertIsNone(result)
        mock_print.assert_called_with("Ошибка: некорректные координаты bounding_box")

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_aircraft_in_area_no_states_in_response(self, mock_make_request):
        """Тест: ответ API без поля 'states'."""
        mock_make_request.return_value = {'time': 1234567890}
        result = self.client.get_aircraft_in_area([50, 30, 60, 40])
        self.assertIsNone(result)

    def test_is_valid_coordinates_valid(self):
        """Тест: валидные координаты."""
        result = self.client._is_valid_coordinates(50, 30, 60, 40)
        self.assertTrue(result)

    def test_is_valid_coordinates_invalid_lat(self):
        """Тест: неверная широта (за пределами -90..90)."""
        result = self.client._is_valid_coordinates(-91, 30, 60, 40)
        self.assertFalse(result)

    def test_is_valid_coordinates_invalid_lon(self):
        """Тест: неверная долгота (за пределами -180..180)."""
        result = self.client._is_valid_coordinates(50, -181, 60, 40)
        self.assertFalse(result)

    def test_is_valid_coordinates_lamin_greater_than_lamax(self):
        """Тест: lamin > lamax (некорректный порядок)."""
        result = self.client._is_valid_coordinates(60, 30, 50, 40)
        self.assertFalse(result)

    def test_clean_callsign_valid(self):
        """Тест: очистка валидного позывного."""
        result = self.client._clean_callsign(" TEST123 ")
        self.assertEqual(result, "TEST123")

    def test_clean_callsign_null(self):
        """Тест: позывной 'NULL'."""
        result = self.client._clean_callsign("NULL")
        self.assertIsNone(result)

    def test_clean_callsign_empty(self):
        """Тест: пустой позывной."""
        result = self.client._clean_callsign("")
        self.assertIsNone(result)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_parse_aircraft_states_valid_data(self, mock_make_request):
        """Тест: парсинг валидных данных о состоянии самолётов."""
        states = [
            ['ABC123', 'TEST123', 'RU', 1672531199, None, 37.6176, 55.7558, 10000, False, 250, 270, 0, [1, 2, 3], 10100, '1234', False, 1]
        ]
        parsed = self.client._parse_aircraft_states(states)
        self.assertEqual(len(parsed), 1)
        aircraft = parsed
        self.assertEqual(aircraft['icao24'], 'ABC123')
        self.assertEqual(aircraft['callsign'], 'TEST123')

    @patch('builtins.print')
    @patch('src.api_base.BaseAPIClient._make_request')
    def test_parse_aircraft_states_invalid_data(self, mock_make_request, mock_print):
        """Тест: парсинг некорректных данных (недостаточное количество полей)."""
        states = [['ABC123']]  # Только один элемент
        parsed = self.client._parse_aircraft_states(states)
        self.assertEqual(len(parsed), 0)
        mock_print.assert_called_with("Ошибка парсинга данных самолёта: list index out of range")

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_is_available_success(self, mock_make_request):
        """Тест: API доступно (успешный тестовый запрос)."""
        mock_make_request.return_value = {
            'time': 1234567890,
            'states': [['TEST', 'TEST', 'XX', 0, None, 0.0, 0.0, 0, False, 0, 0, 0, [], 0, '0000', False, 0]]
        }

        result = self.client.is_available()
        self.assertTrue(result)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_is_available_failure(self, mock_make_request):
        """Тест: API недоступно (ошибка или пустой ответ)."""
        mock_make_request.return_value = None
        result = self.client.is_available()
        self.assertFalse(result)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_all_aircraft_success(self, mock_make_request):
        """Тест: успешное получение всех самолётов без ограничения по области."""
        # Мокируем ответ API
        mock_response = {
            'time': 1672531200,
            'states': [
                ['ABC123', 'FLIGHT123', 'RU', 1672531200, None, 37.6176, 55.7558, 10000, False, 250, 270, 0, [1, 2, 3],
                 10100, '1234', False, 1],
                ['DEF456', 'FLIGHT456', 'US', 1672531201, None, -122.4194, 37.7749, 8000, True, 200, 180, -1, [4, 5],
                 8500, '5678', True, 2]
            ]
        }
        mock_make_request.return_value = mock_response

        # Выполняем тестируемый метод
        result = self.client.get_all_aircraft()

        # Проверки результата
        self.assertIsNotNone(result)
        self.assertEqual(result['time'], 1672531200)
        self.assertEqual(result['total_aircrafts'], 2)  # Так как в states 2 самолёта

        # Проверка данных первого самолёта
        aircraft1 = result['aircrafts']
        self.assertEqual(aircraft1['icao24'], 'ABC123')
        self.assertEqual(aircraft1['callsign'], 'FLIGHT123')
        self.assertEqual(aircraft1['origin_country'], 'RU')
        self.assertFalse(aircraft1['on_ground'])
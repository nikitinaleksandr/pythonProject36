import unittest
from unittest.mock import patch, MagicMock
from src.nominatim_client import NominatimClient

class TestNominatimClient(unittest.TestCase):
    def setUp(self):
        self.client = NominatimClient(user_agent="TestApp")

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_country_coordinates_success(self, mock_make_request):
        """Тест: успешное получение координат страны."""
        # Мокируем ответ API
        mock_response = [{
            'display_name': 'Russia',
            'lat': '55.7558',
            'lon': '37.6176',
            'boundingbox': ['50.0', '60.0', '30.0', '40.0'],
            'importance': 0.8,
            'osm_id': 12345,
            'osm_type': 'relation',
            'address': {
                'country': 'Russia',
                'country_code': 'RU'
            }
        }]
        mock_make_request.return_value = mock_response

        result = self.client.get_country_coordinates('Russia')

        self.assertIsNotNone(result)
        self.assertEqual(result['name'], 'Russia')
        self.assertEqual(result['country'], 'Russia')
        self.assertEqual(result['country_code'], 'RU')
        self.assertEqual(result['lat'], 55.7558)
        self.assertEqual(result['lon'], 37.6176)
        self.assertEqual(result['boundingbox'], [50.0, 60.0, 30.0, 40.0])
        self.assertEqual(result['importance'], 0.8)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_country_coordinates_no_results(self, mock_make_request):
        """Тест: страна не найдена (пустой ответ)."""
        mock_make_request.return_value = []

        result = self.client.get_country_coordinates('NonExistentCountry')

        self.assertIsNone(result)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_country_coordinates_conversion_error(self, mock_make_request):
        """Тест: ошибка преобразования данных (некорректные координаты)."""
        mock_response = [{
            'display_name': 'Test Country',
            'lat': 'invalid_lat',
            'lon': 'invalid_lon',
            'boundingbox': ['a', 'b', 'c', 'd'],
            'address': {}
        }]
        mock_make_request.return_value = mock_response

        with patch('builtins.print') as mock_print:
            result = self.client.get_country_coordinates('Test Country')
            self.assertIsNone(result)
            mock_print.assert_called_with(
                "Ошибка преобразования данных для страны Test Country: could not convert string to float: 'invalid_lat'"
            )

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_is_available_success(self, mock_make_request):
        """Тест: API доступно (успешный тестовый запрос)."""
        mock_make_request.return_value = [{'display_name': 'Russia'}]

        result = self.client.is_available()

        self.assertTrue(result)
        # Проверяем, что был вызван _make_request с правильными параметрами
        mock_make_request.assert_called_once_with(
            "/search",
            {'q': 'Russia', 'format': 'json', 'limit': 1}
        )

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_is_available_failure(self, mock_make_request):
        """Тест: API недоступно (ошибка или пустой ответ)."""
        # Случай 1: пустой ответ
        mock_make_request.return_value = []
        result1 = self.client.is_available()
        self.assertFalse(result1)

        # Случай 2: None в качестве ответа
        mock_make_request.return_value = None
        result2 = self.client.is_available()
        self.assertFalse(result2)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_reverse_geocode_success(self, mock_make_request):
        """Тест: успешное обратное геокодирование."""
        expected_response = {
            'display_name': 'Moscow, Russia',
            'lat': '55.7558',
            'lon': '37.6176'
        }
        mock_make_request.return_value = expected_response

        result = self.client.reverse_geocode(55.7558, 37.6176)

        self.assertEqual(result, expected_response)
        mock_make_request.assert_called_once_with(
            "/reverse",
            {
                'lat': 55.7558,
                'lon': 37.6176,
                'format': 'json',
                'addressdetails': '1'
            }
        )

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_reverse_geocode_with_additional_params(self, mock_make_request):
        """Тест: обратное геокодирование с дополнительными параметрами."""
        mock_make_request.return_value = {'display_name': 'Custom Location'}


        result = self.client.reverse_geocode(
            55.7558, 37.6176,
            language='en',
            zoom=10
        )

        self.assertEqual(result['display_name'], 'Custom Location')
        # Проверяем, что дополнительные параметры были добавлены
        called_params = mock_make_request.call_args[0][1]
        self.assertEqual(called_params['language'], 'en')
        self.assertEqual(called_params['zoom'], 10)

    @patch('src.api_base.BaseAPIClient._make_request')
    def test_get_data_calls_get_country_coordinates(self, mock_get_country):
        """Тест: get_data делегирует вызов get_country_coordinates."""
        self.client.get_data('Russia', limit=5)

        mock_get_country.assert_called_once_with('Russia', limit=5)

    def test_init_sets_user_agent(self):
        """Тест: конструктор правильно устанавливает User-Agent."""
        client = NominatimClient(user_agent="MyTestApp/1.0")
        self.assertEqual(
            client.session.headers['User-Agent'],
            "MyTestApp/1.0"
        )

if __name__ == '__main__':
    unittest.main()
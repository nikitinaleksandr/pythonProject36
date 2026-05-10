import unittest
from unittest.mock import patch, MagicMock
import requests
from src.api_base import BaseAPIClient


class TestBaseAPIClient(unittest.TestCase):

    def test_cannot_instantiate_abstract_class(self):
        """Тест: нельзя создать экземпляр абстрактного класса напрямую."""
        with self.assertRaises(TypeError):
            BaseAPIClient("https://api.example.com")

    def test_init_sets_correct_attributes(self):
        """Тест: инициализация устанавливает атрибуты (base_url, timeout, session)."""
        # Создаем подкласс, чтобы обойти абстрактность
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com", timeout=30)
        self.assertEqual(client.base_url, "https://api.example.com")
        self.assertEqual(client.timeout, 30)
        self.assertIsInstance(client.session, requests.Session)

    def test_init_normalizes_base_url(self):
        """Тест: базовый URL очищается от лишних слешей."""
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com/")
        self.assertEqual(client.base_url, "https://api.example.com")  # без слеша в конце

    def test_make_request_success(self):
        """Тест: успешный HTTP-запрос (200 OK, корректный JSON)."""
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com")

        # Мокаем ответ сервера
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"key": "value"}

        # Мокаем сам запрос
        with patch.object(requests.Session, 'get') as mock_get:
            mock_get.return_value = mock_response
            result = client._make_request("endpoint", params={"q": "test"})

        self.assertEqual(result, {"key": "value"})
        mock_get.assert_called_once_with(
            "https://api.example.com/endpoint",
            params={"q": "test"},
            headers=client.session.headers,
            timeout=10
        )

    def test_make_request_http_error(self):
        """Тест: обработка HTTP-ошибок (4xx, 5xx)."""
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com")

        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("Not Found")

        with patch.object(requests.Session, 'get') as mock_get:
            mock_get.return_value = mock_response
            result = client._make_request("endpoint")

        self.assertIsNone(result)  # Метод возвращает None при ошибке

    def test_make_request_network_error(self):
        """Тест: обработка сетевых ошибок (ConnectionError, Timeout)."""
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com")

        with patch.object(requests.Session, 'get') as mock_get:
            mock_get.side_effect = requests.exceptions.ConnectionError("Connection refused")
            result = client._make_request("endpoint")

        self.assertIsNone(result)

    def test_make_request_json_parse_error(self):
        """Тест: обработка ошибки парсинга JSON (невалидный ответ)."""
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com")

        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.side_effect = ValueError("Invalid JSON")

        with patch.object(requests.Session, 'get') as mock_get:
            mock_get.return_value = mock_response
            result = client._make_request("endpoint")

        self.assertIsNone(result)

    def test_close_method(self):
        """Тест: метод close вызывает close у сессии."""
        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com")
        with patch.object(client.session, 'close') as mock_close:
            client.close()
            mock_close.assert_called_once()

    def test_headers_are_set_correctly(self):
        """Тест: заголовки установлены в сессии при инициализации."""

        class TestClient(BaseAPIClient):
            def get_data(self, **kwargs):
                pass

            def is_available(self):
                pass

        client = TestClient("https://api.example.com")
        self.assertEqual(client.session.headers['Accept'], 'application/json')
        self.assertEqual(client.session.headers['Content-Type'], 'application/json')


if __name__ == '__main__':
    unittest.main()
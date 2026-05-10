import unittest
from unittest.mock import patch, MagicMock
from io import StringIO
from src.flight_tracker import FlightTracker
from src.aircraft import Aircraft
from your_module import UserInterface  # замените на актуальный путь


class TestUserInterface(unittest.TestCase):

    def setUp(self):
        """Создаем тестовый трекер и интерфейс перед каждым тестом."""
        self.tracker = MagicMock(spec=FlightTracker)
        self.ui = UserInterface(self.tracker)

    @patch('sys.stdout', new_callable=StringIO)
    def test_run_shows_menu(self, mock_stdout):
        """Тест: при запуске выводится главное меню."""
        with patch('builtins.input', return_value='8'):  # Сразу выходим
            self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("Главное меню:", output)
        self.assertIn("1. Обновить данные от OpenSky API", output)
        self.assertIn("8. Выход", output)

    @patch('builtins.input', return_value='1')
    @patch('sys.stdout', new_callable=StringIO)
    def test_update_data_success(self, mock_stdout, mock_input):
        """Тест: успешное обновление данных."""
        self.tracker.update_aircraft_data.return_value = True
        self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("🔄 Обновление данных от OpenSky API...", output)
        self.assertIn("✅ Данные успешно обновлены", output)

    @patch('builtins.input', return_value='1')
    @patch('sys.stdout', new_callable=StringIO)
    def test_update_data_failure(self, mock_stdout, mock_input):
        """Тест: ошибка при обновлении данных."""
        self.tracker.update_aircraft_data.return_value = False
        self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("❌ Ошибка при обновлении данных", output)

    @patch('builtins.input', return_value='3')
    @patch('sys.stdout', new_callable=StringIO)
    def test_show_aircraft_by_icao_found(self, mock_stdout, mock_input):
        """Тест: поиск самолёта по ICAO — самолёт найден."""
        aircraft = Aircraft(icao24="ABC123", callsign="TEST123", origin_country="RU")
        self.tracker.get_aircraft_by_icao.return_value = aircraft
        with patch('builtins.input', side_effect=['ABC123', '8']):  # Вводим ICAO и выходим
            self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("ICAO24: ABC123", output)
        self.assertIn("Позывной: TEST123", output)

    @patch('builtins.input', return_value='3')
    @patch('sys.stdout', new_callable=StringIO)
    def test_show_aircraft_by_icao_not_found(self, mock_stdout, mock_input):
        """Тест: поиск самолёта по ICAO — самолёт не найден."""
        self.tracker.get_aircraft_by_icao.return_value = None
        with patch('builtins.input', side_effect=['XYZ999', '8']):
            self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("❌ Самолёт с ICAO24 'XYZ999' не найден", output)

    @patch('builtins.input', return_value='4')
    @patch('sys.stdout', new_callable=StringIO)
    def test_show_airborne_aircrafts_empty(self, mock_stdout, mock_input):
        """Тест: показать самолёты в воздухе — список пуст."""
        self.tracker.get_airborne_aircrafts.return_value = []
        self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("🛬 В данный момент нет самолётов в воздухе", output)

    @patch('builtins.input', return_value='5')
    @patch('sys.stdout', new_callable=StringIO)
    def test_show_by_country_empty(self, mock_stdout, mock_input):
        """Тест: показать самолёты по стране — не найдено."""
        self.tracker.get_aircrafts_by_country.return_value = []
        with patch('builtins.input', return_value='Russia'):
            self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("❌ Самолёты из страны 'Russia' не найдены", output)

    @patch('builtins.input', return_value='6')
    @patch('sys.stdout', new_callable=StringIO)
    def test_show_highest_aircraft_none(self, mock_stdout, mock_input):
        """Тест: самый высоко летящий самолёт — нет данных."""
        self.tracker.get_highest_aircraft.return_value = None
        self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("❌ Нет данных о высоте полёта самолётов", output)

    @patch('builtins.input', return_value='7')
    @patch('sys.stdout', new_callable=StringIO)
    def test_show_statistics(self, mock_stdout, mock_input):
        """Тест: вывод сводной статистики."""
        stats = {
            'total_aircrafts': 100,
            'airborne': 50,
            'grounded': 50,
            'countries_count': 20,
            'highest_altitude': 12000.0,
            'last_update': '2023-10-01 12:00:00'
        }
        self.tracker.get_summary_stats.return_value = stats
        self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("Всего самолётов: 100", output)
        self.assertIn("Максимальная высота: 12000 м", output)
        self.assertIn("Последнее обновление: 2023-10-01 12:00:00", output)

    @patch('builtins.input', return_value='9')
    @patch('sys.stdout', new_callable=StringIO)
    def test_invalid_choice(self, mock_stdout, mock_input):
        """Тест: неверный ввод в меню."""
        self.ui.run()
        output = mock_stdout.getvalue()
        self.assertIn("❌ Неверный выбор. Попробуйте снова.", output)


if __name__ == '__main__':
    unittest.main()
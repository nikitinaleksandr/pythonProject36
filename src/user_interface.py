import sys
from typing import List, Optional
from src.flight_tracker import FlightTracker
from src.aircraft import Aircraft


class UserInterface:
    """
    Класс пользовательского интерфейса для системы отслеживания полётов.


    Предоставляет консольный интерфейс для взаимодействия с FlightTracker.
    """

    def __init__(self, flight_tracker: FlightTracker):
        """
        Инициализация пользовательского интерфейса.

        Args:
            flight_tracker (FlightTracker): Экземпляр трекера полётов.
        """
        self.tracker = flight_tracker


    def run(self):
        """Запускает интерактивный режим работы с системой."""
        print("✈️ Система отслеживания воздушных судов")
        print("=" * 40)

        while True:
            self._show_menu()
            choice = input("\nВыберите действие (1–8): ").strip()

            if choice == '1':
                self._update_data()
            elif choice == '2':
                self._load_from_storage()
            elif choice == '3':
                self._show_aircraft_by_icao()
            elif choice == '4':
                self._show_airborne_aircrafts()
            elif choice == '5':
                self._show_by_country()
            elif choice == '6':
                self._show_highest_aircraft()
            elif choice == '7':
                self._show_statistics()
            elif choice == '8':
                print("👋 До свидания!")
                break
            else:
                print("❌ Неверный выбор. Попробуйте снова.")

    def _show_menu(self):
        """Отображает главное меню."""
        print("\nГлавное меню:")
        print("1. Обновить данные от OpenSky API")
        print("2. Загрузить данные из хранилища")
        print("3. Найти самолёт по ICAO24‑идентификатору")
        print("4. Показать самолёты в воздухе")
        print("5. Показать самолёты по стране")
        print("6. Показать самый высоко летящий самолёт")
        print("7. Показать сводную статистику")
        print("8. Выход")

    def _update_data(self):
        """Обновляет данные через FlightTracker."""
        print("🔄 Обновление данных от OpenSky API...")
        success = self.tracker.update_aircraft_data()
        if success:
            print("✅ Данные успешно обновлены")
        else:
            print("❌ Ошибка при обновлении данных")

    def _load_from_storage(self):
        """Загружает данные из хранилища."""
        print("📥 Загрузка данных из хранилища...")
        success = self.tracker.load_from_storage()
        if success:
            count = self.tracker.get_total_count()
            print(f"✅ Загружено {count} записей")
        else:
            print("❌ Ошибка при загрузке данных")

    def _show_aircraft_by_icao(self):
        """Показывает информацию о самолёте по ICAO24."""
        icao = input("Введите ICAO24‑идентификатор: ").strip().upper()
        aircraft = self.tracker.get_aircraft_by_icao(icao)
        if aircraft:
            self._display_aircraft_info(aircraft)
        else:
            print(f"❌ Самолёт с ICAO24 '{icao}' не найден")

    def _show_airborne_aircrafts(self):
        """Показывает все самолёты в воздухе."""
        airborne = self.tracker.get_airborne_aircrafts()
        if airborne:
            print(f"\n✈️ Самолёты в воздухе ({len(airborne)}):")
            for i, aircraft in enumerate(airborne, 1):
                print(f"{i}. {self._format_aircraft_brief(aircraft)}")
        else:
            print("🛬 В данный момент нет самолётов в воздухе")

    def _show_by_country(self):
        """Показывает самолёты по выбранной стране."""
        country = input("Введите название страны: ").strip()
        aircrafts = self.tracker.get_aircrafts_by_country(country)
        if aircrafts:
            print(f"\n🌎 Самолёты из '{country}' ({len(aircrafts)}):")
            for i, aircraft in enumerate(aircrafts, 1):
                print(f"{i}. {self._format_aircraft_brief(aircraft)}")
        else:
            print(f"❌ Самолёты из страны '{country}' не найдены")

    def _show_highest_aircraft(self):
        """Показывает самый высоко летящий самолёт."""
        highest = self.tracker.get_highest_aircraft()
        if highest:
            print("\n⛰️ Самый высоко летящий самолёт:")
            self._display_aircraft_info(highest)
        else:
            print("❌ Нет данных о высоте полёта самолётов")

    def _show_statistics(self):
        """Показывает сводную статистику."""
        stats = self.tracker.get_summary_stats()
        print("\n📊 Сводная статистика:")
        print(f"Всего самолётов: {stats['total_aircrafts']}")
        print(f"В воздухе: {stats['airborne']}")
        print(f"На земле: {stats['grounded']}")
        print(f"Количество стран: {stats['countries_count']}")

        if stats['highest_altitude'] is not None:
            altitude = stats['highest_altitude']
            print(f"Максимальная высота: {altitude:.0f} м")
        else:
            print("Максимальная высота: данные отсутствуют")

        if stats['last_update']:
            print(f"Последнее обновление: {stats['last_update']}")

    def _format_aircraft_brief(self, aircraft: Aircraft) -> str:
        """Форматирует краткую информацию о самолёте."""
        callsign = aircraft.callsign or "N/A"
        altitude = aircraft.get_altitude() or 0
        country = aircraft.origin_country or "Unknown"
        return f"{aircraft.icao24} | {callsign} | {country} | {altitude:.0f} м"


    def _display_aircraft_info(self, aircraft: Aircraft):
        """Отображает полную информацию о самолёте."""
        print("\n" + "=" * 50)
        print("🛩️ ИНФОРМАЦИЯ О САМОЛЁТЕ")
        print("=" * 50)
        print(f"ICAO24: {aircraft.icao24}")
        print(f"Позывной: {aircraft.callsign or 'Не указан'}")
        print(f"Страна: {aircraft.origin_country or 'Не указана'}")
        print(f"Долгота: {aircraft.longitude or 'N/A'}")
        print(f"Широта: {aircraft.latitude or 'N/A'}")
        print(f"Барометрическая высота: {aircraft.baro_altitude or 'N/A'} м")
        print(f"Геопотенциальная высота: {aircraft.geo_altitude or 'N/A'} м")
        print(f"Скорость: {aircraft.velocity or 'N/A'} м/с")
        print(f"Курс: {aircraft.heading or 'N/A'}°")
        print(f"Вертикальная скорость: {aircraft.vertical_rate or 'N/A'} м/с")
        print(f"На земле: {'Да' if aircraft.on_ground else 'Нет'}")
        print(f"SPI: {'Да' if aircraft.spi else 'Нет'}")
        print(f"Код Squawk: {aircraft.squawk or 'N/A'}")
        print(f"Источник позиции: {aircraft.position_source or 'N/A'}")
        altitude = aircraft.get_altitude()
        print(f"Текущая высота: {altitude:.0f} м" if altitude else "Текущая высота: N/A")
        last_contact = aircraft.get_last_contact_time()
        print(f"Последний контакт: {last_contact}" if last_contact else "Последний контакт: N/A")
        sensors = aircraft.sensors or []
        print(f"Датчики: {', '.join(map(str, sensors)) if sensors else 'N/A'}")
        print("=" * 50)
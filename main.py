from src.flight_tracker import FlightTracker
from src.nominatim_client import NominatimClient
from src.opensky_client import OpenSkyClient
from src.json_storage import JSONStorage
from src.user_interface import UserInterface
import sys


def main():
    """
    Основная функция запуска приложения для отслеживания самолётов.

    Создаёт экземпляр трекера с подключёнными API‑клиентами и хранилищем,
    затем запускает интерактивный режим взаимодействия с пользователем.
    """
    print(" Запуск системы отслеживания самолётов...\n")

    try:
        # Создаём клиентов для API
        nominatim_client = NominatimClient(
            user_agent="FlightTrackerApp/1.0 (example@email.com)"
        )
        opensky_client = OpenSkyClient()  # Для базового доступа логин/пароль не нужны


        # Создаём хранилище для данных
        storage = JSONStorage("aircraft_data.json")


        # Инициализируем основной трекер
        tracker = FlightTracker(
            nominatim_client=nominatim_client,
            opensky_client=opensky_client,
            storage=storage
        )

        print(" Все компоненты успешно инициализированы.")
        print("=" * 50)

        # Запускаем интерактивный режим
        UserInterface(tracker).run()

    except Exception as e:
        print(f" Критическая ошибка при запуске приложения: {e}")
        sys.exit(1)

    finally:
        # Гарантированно закрываем сессии API при завершении
        if 'nominatim_client' in locals():
            nominatim_client.close()
        if 'opensky_client' in locals():
            opensky_client.close()


if __name__ == "__main__":
    main()
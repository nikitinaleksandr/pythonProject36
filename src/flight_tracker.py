from typing import List, Optional
from src.aircraft import Aircraft
from src.file_storage_base import FileStorageBase
from src.nominatim_client import NominatimClient
from src.opensky_client import OpenSkyClient

class FlightTracker:
    """
    Основной класс системы отслеживания воздушных судов.

    Координирует работу API‑клиентов и хранилища данных.
    """

    def __init__(
        self,
        nominatim_client: NominatimClient,
        opensky_client: OpenSkyClient,
        storage: FileStorageBase
    ):
        """
        Инициализация трекера полётов.

        Args:
            nominatim_client (NominatimClient): Клиент для геокодирования через Nominatim.
            opensky_client (OpenSkyClient): Клиент для получения данных о самолётах через OpenSky.
            storage (FileStorageBase): Хранилище данных (JSON, CSV, Excel и т. д.).
        """
        self.nominatim_client = nominatim_client
        self.opensky_client = opensky_client
        self.storage = storage
        self._aircrafts: List[Aircraft] = []

    def update_aircraft_data(self) -> bool:
        """
        Обновляет данные о воздушных судах: запрашивает актуальные данные у OpenSky и сохраняет в хранилище.

        Returns:
            bool: True при успешном обновлении, False при ошибке.
        """
        try:
            # Получаем актуальные данные о самолётах
            raw_data = self.opensky_client.get_states()
            if not raw_data:
                print("⚠️  Нет данных от OpenSky API")
                return False

            # Преобразуем сырые данные в объекты Aircraft
            new_aircrafts = self._parse_opensky_data(raw_data)
            self._aircrafts = new_aircrafts

            # Сохраняем в хранилище
            if self.storage.save(new_aircrafts):
                print(f"✅ Обновлено {len(new_aircrafts)} записей о воздушных судах")
                return True
            else:
                print("❌ Не удалось сохранить данные в хранилище")
                return False
        except Exception as e:
            print(f"❌ Ошибка при обновлении данных: {e}")
            return False

    def _parse_opensky_data(self, raw_data: dict) -> List[Aircraft]:
        """
        Парсит сырые данные от OpenSky API и преобразует в список объектов Aircraft.

        Args:
            raw_data (dict): Сырые данные от OpenSky API.

        Returns:
            List[Aircraft]: Список объектов Aircraft.
        """
        aircrafts = []
        states = raw_data.get('states', [])
        for state in states:
            try:
                aircraft = Aircraft(
                    icao24=state[0],
            callsign=state[1].strip() if state[1] else None,
            origin_country=state[2],
            last_contact=state[3],
            longitude=state[5],
            latitude=state[6],
            baro_altitude=state[7],
            on_ground=bool(state[8]),
            velocity=state[9],
            heading=state[10],
            vertical_rate=state[11],
            sensors=state[12],
            geo_altitude=state[13],
            squawk=state[14],
            spi=bool(state[15]),
            position_source=state[16]
        )
                aircrafts.append(aircraft)
            except (IndexError, ValueError) as e:
                print(f"⚠️  Пропущен некорректный элемент данных: {e}")
        return aircrafts

    def load_from_storage(self) -> bool:
        """
        Загружает данные о самолётах из хранилища.

        Returns:
            bool: True при успешной загрузке, False при ошибке.
        """
        try:
            loaded_aircrafts = self.storage.load()
            self._aircrafts = loaded_aircrafts
            print(f"✅ Загружено {len(loaded_aircrafts)} записей из хранилища")
            return True
        except Exception as e:
            print(f"❌ Ошибка при загрузке из хранилища: {e}")
            return False

    def get_aircraft_by_icao(self, icao24: str) -> Optional[Aircraft]:
        """
        Находит самолёт по его ICAO24‑идентификатору.

        Args:
            icao24 (str): ICAO 24‑bit address.

        Returns:
            Optional[Aircraft]: Объект Aircraft или None, если не найден.
        """
        for aircraft in self._aircrafts:
            if aircraft.icao24 == icao24:
                return aircraft
        return None

    def get_airborne_aircrafts(self) -> List[Aircraft]:
        """
        Возвращает список самолётов, находящихся в воздухе.

        Returns:
            List[Aircraft]: Список самолётов в воздухе.
        """
        return [ac for ac in self._aircrafts if ac.is_airborne()]

    def get_aircrafts_by_country(self, country: str) -> List[Aircraft]:
        """
        Возвращает список самолётов из указанной страны.

        Args:
            country (str): Название страны.

        Returns:
            List[Aircraft]: Список самолётов из данной страны.
        """
        return [
            ac for ac in self._aircrafts
            if ac.origin_country and country.lower() in ac.origin_country.lower()
        ]

    def get_highest_aircraft(self) -> Optional[Aircraft]:
        """
        Находит самый высоко летящий самолёт.

        Returns:
            Optional[Aircraft]: Самый высоко летящий самолёт или None.
        """
        airborne = self.get_airborne_aircrafts()
        if not airborne:
            return None
        return max(airborne, key=lambda ac: ac.get_altitude() or 0)

    def get_total_count(self) -> int:
        """
        Возвращает общее количество отслеживаемых самолётов.


        Returns:
            int: Количество самолётов.
        """
        return len(self._aircrafts)

    def clear_data(self) -> bool:
        """
        Очищает все данные (и в памяти, и в хранилище).

        Returns:
            bool: True при успехе, False при ошибке.
        """
        self._aircrafts.clear()
        return self.storage.clear()


    def get_summary_stats(self) -> dict:
        """
        Возвращает сводную статистику по отслеживаемым самолётам.

        Returns:
            dict: Словарь с статистикой.
        """
        total = self.get_total_count()
        airborne = len(self.get_airborne_aircrafts())
        countries = set(ac.origin_country for ac in self._aircrafts if ac.origin_country)
        highest = self.get_highest_aircraft()

        return {
            'total_aircrafts': total,
            'airborne': airborne,
            'grounded': total - airborne,
            'countries_count': len(countries),
            'highest_altitude': highest.get_altitude() if highest else None,
            'last_update': highest.get_last_contact_time() if highest else None
        }

    def get_top_n_highest(self, n: int) -> List[Aircraft]:
        """
        Возвращает топ‑N самых высоко летящих самолётов.


        Args:
            n (int): Количество самолётов для возврата (должно быть > 0).

        Returns:
            List[Aircraft]: Список из N самых высоко летящих самолётов (или меньше, если всего самолётов меньше N).
        """
        if n <= 0:
            return []

        airborne = self.get_airborne_aircrafts()
        if not airborne:
            return []

        # Сортируем самолёты по высоте (в порядке убывания) и берём первые N
        sorted_aircrafts = sorted(
            airborne,
            key=lambda ac: ac.get_altitude() or 0,
            reverse=True
        )
        return sorted_aircrafts[:n]
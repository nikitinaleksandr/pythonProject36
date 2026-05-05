import os
from typing import List, Dict, Any
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from src.aircraft import Aircraft


class ExcelStorage:
    """
    Класс для хранения данных о воздушных судах в формате Excel (.xlsx).

    Использует библиотеку openpyxl для работы с файлами Excel.
    """

    def __init__(self, filename: str):
        """
        Инициализация хранилища Excel.

        Args:
            filename (str): Имя Excel‑файла для хранения данных.
        """
        self.filename = filename
        self.fieldnames = [
            'ICAO24', 'Callsign', 'Country', 'Last Contact',
            'Longitude', 'Latitude', 'Baro Altitude', 'On Ground',
            'Velocity', 'Heading', 'Vertical Rate', 'Sensors',
            'Geo Altitude', 'Squawk', 'SPI', 'Position Source',
            'Altitude', 'Is Airborne', 'Last Contact Time'
        ]

    def save(self, aircrafts: List[Aircraft]) -> bool:
        """
        Сохраняет список самолётов в Excel‑файл.

        Args:
            aircrafts (List[Aircraft]): Список объектов Aircraft для сохранения.

        Returns:
            bool: True при успешном сохранении, False при ошибке.
        """
        try:
            # Преобразуем объекты Aircraft в словари
            data_to_save = [aircraft.to_dict() for aircraft in aircrafts]

            # Создаём новую книгу или загружаем существующую
            if os.path.isfile(self.filename):
                wb = load_workbook(self.filename)
                # Удаляем старый лист, если он существует
                if 'Aircraft Data' in wb.sheetnames:
                    del wb['Aircraft Data']
            else:
                wb = Workbook()

            ws = wb.create_sheet('Aircraft Data')

            # Записываем заголовок
            ws.append(self.fieldnames)

            # Стилизуем заголовок
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")

            for cell in ws[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(horizontal='center')

            # Записываем данные
            for row_data in data_to_save:
                row = []
                for field in self.fieldnames:
                    key = field.lower().replace(' ', '_')
                    value = row_data.get(key, '')

                    # Обрабатываем специальные поля
            if key == 'sensors' and isinstance(value, list):
                value = ';'.join(map(str, value))
            elif key == 'last_contact_time' and value:
                value = value.strftime('%Y-%m-%d %H:%M:%S') if hasattr(value, 'strftime') else str(value)
            row.append(value)
                ws.append(row)

            # Автоподбор ширины колонок
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width

            # Сохраняем файл
            wb.save(self.filename)
            print(f"✅ Данные успешно сохранены в {self.filename} ({len(aircrafts)} записей)")
            return True

        except Exception as e:
            print(f"❌ Ошибка при сохранении в Excel: {e}")
            return False

    def load(self) -> List[Aircraft]:
        """
        Загружает данные о самолётах из Excel‑файла.

        Returns:
            List[Aircraft]: Список объектов Aircraft.
        """
        aircrafts = []
        if not os.path.isfile(self.filename):
            print(f"⚠️  Файл {self.filename} не найден.")
            return aircrafts

        try:
            wb = load_workbook(self.filename, data_only=True)
            if 'Aircraft Data' not in wb.sheetnames:
                print("❌ В файле нет листа 'Aircraft Data'")
                return aircrafts

            ws = wb['Aircraft Data']

            # Получаем заголовки (первая строка)
            headers = [cell.value for cell in ws[1]]

            # Сопоставляем заголовки с полями класса
            header_mapping = {}
            for i, header in enumerate(headers):
                if header in self.fieldnames:
                    header_mapping[header] = i

            # Читаем данные (начиная со второй строки)
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not any(row):  # Пропускаем пустые строки
                    continue

                data = {}
                for header, col_idx in header_mapping.items():
                    if col_idx < len(row):
                data[header.lower().replace(' ', '_')] = row[col_idx]

                # Восстанавливаем сложные поля
                sensors_str = data.get('sensors', '')
                if sensors_str:
                    data['sensors'] = [int(x) for x in str(sensors_str).split(';') if x.strip().isdigit()]
                else:
                    data['sensors'] = []

                last_contact_str = data.get('last_contact_time', '')
                if last_contact_str:
                    from datetime import datetime
            try:
                data['last_contact_time'] = datetime.strptime(
                    str(last_contact_str), '%Y-%m-%d %H:%M:%S'
        )
            except ValueError:
                data['last_contact_time'] = None

                # Создаём объект Aircraft
                aircraft = Aircraft(
                    icao24=data.get('icao24', ''),
            callsign=data.get('callsign'),
            origin_country=data.get('country'),
            last_contact=int(data.get('last_contact')) if data.get('last_contact') else None,
            longitude=float(data.get('longitude')) if data.get('longitude') else None,
            latitude=float(data.get('latitude')) if data.get('latitude') else None,
            baro_altitude=float(data.get('baro_altitude')) if data.get('baro_altitude') else None,
            on_ground=bool(data.get('on_ground')),
            velocity=float(data.get('velocity')) if data.get('velocity') else None,
            heading=float(data.get('heading')) if data.get('heading') else None,
            vertical_rate=float(data.get('vertical_rate')) if data.get('vertical_rate') else None,
            sensors=data.get('sensors'),
            geo_altitude=float(data.get('geo_altitude')) if data.get('geo_altitude') else None,
            squawk=data.get('squawk'),
            spi=bool(data.get('spi')),
            position_source=int(data.get('position_source')) if data.get('position_source') else None
        )
                aircrafts.append(aircraft)

            print(f"✅ Данные успешно загружены из {self.filename} ({len(aircrafts)} записей)")
            return aircrafts

        except Exception as e:
            print(f"❌ Ошибка при загрузке из Excel: {e}")
            return []

    def clear(self) -> bool:
        """
        Очищает Excel‑файл (создаёт новый с заголовком).

        Returns:
            bool: True при успехе, False при ошибке.
        """
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = 'Aircraft Data'
            ws.append(self.fieldnames)
            wb.save(self.filename)
            print(f"🗑️  Файл {self.filename} очищен и создан заново")
            return True
        except Exception as e
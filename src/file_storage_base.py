from abc import ABC, abstractmethod
from typing import List
from src.aircraft import Aircraft


class FileStorageBase(ABC):
    """
    Абстрактный базовый класс для всех типов файлового хранилища.

    Определяет единый интерфейс для работы с данными о воздушных судах.
    Позволяет легко добавлять новые форматы хранения (JSON, CSV, Excel и т. д.).
    """

    @abstractmethod
    def save(self, aircrafts: List[Aircraft]) -> bool:
        """
        Сохраняет список самолётов в файл.

        Args:
            aircrafts (List[Aircraft]): Список объектов Aircraft для сохранения.

        Returns:
            bool: True при успешном сохранении, False при ошибке.
        """
        pass

    @abstractmethod
    def load(self) -> List[Aircraft]:
        """
        Загружает данные о самолётах из файла.

        Returns:
            List[Aircraft]: Список объектов Aircraft.
        """
        pass

    @abstractmethod
    def clear(self) -> bool:
        """
        Очищает хранилище (создаёт пустой файл или очищает существующий).

        Returns:
            bool: True при успехе, False при ошибке.
        """
        pass

    @abstractmethod
    def exists(self) -> bool:
        """
        Проверяет существование файла хранилища.

        Returns:
            bool: True, если файл существует, иначе False.
        """
        pass

    @abstractmethod
    def get_file_size(self) -> int:
        """
        Возвращает размер файла хранилища в байтах.

        Returns:
            int: Размер файла в байтах или 0, если файла нет.
        """
        pass

    def _validate_aircraft_list(self, aircrafts: List[Aircraft]) -> bool:
        """
        Вспомогательный метод для валидации списка самолётов перед сохранением.

        Args:
            aircrafts (List[Aircraft]): Список самолётов для проверки.

        Returns:
            bool: True, если список валиден, False в противном случае.
        """
        if not isinstance(aircrafts, list):
            print("❌ Ошибка: ожидался список объектов Aircraft")
            return False

        if len(aircrafts) == 0:
            print("⚠️  Предупреждение: пустой список самолётов для сохранения")
            return True

        for aircraft in aircrafts:
            if not isinstance(aircraft, Aircraft):
                print(f"❌ Ошибка: элемент не является объектом Aircraft: {type(aircraft)}")
                return False
        return True

    def _format_status_message(self, operation: str, success: bool, count: int = 0) -> str:
        """
        Форматирует стандартное сообщение о статусе операции.

        Args:
            operation (str): Название операции ('save', 'load', 'clear').
            success (bool): Успешность операции.
            count (int): Количество обработанных записей (для save/load).

        Returns:
            str: Форматированное сообщение.
        """
        emojis = {
            'save': ('✅', '❌'),
            'load': ('✅', '❌'),
            'clear': ('🗑️', '❌')
        }
        status_emoji = emojis.get(operation, ('✅', '❌'))[0 if success else 1]
        operation_names = {
            'save': 'сохранение',
            'load': 'загрузка',
            'clear': 'очистка'
        }
        base_msg = f"{status_emoji} {operation_names.get(operation, operation).capitalize()}"
        if count > 0:
            base_msg += f" ({count} записей)"
        return base_msg
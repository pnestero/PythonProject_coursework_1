import json
import re

import pandas as pd

from logger_settings import get_logger

logger = get_logger()


def search(file: str, search: str) -> str:
    """
    Поиск транзакций по ключевому слову
    :param file: Путь к файлу
    :param search: Строка для поиска
    :return: JSON-строка
    """
    result_search = []

    try:
        df = pd.read_excel(file)
        logger.info(f"Файл {file} найден, начинаем работку")

        for index, row in df.iterrows():
            category = str(row["Категория"])
            description = str(row["Описание"])
            if category and description:
                if re.search(search, category, re.IGNORECASE) or re.search(search, description, re.IGNORECASE):
                    result_search.append(row.to_dict())
            elif category or description is None:
                print(f"Данные в строке {index} не найдены")

        result_search = json.dumps(result_search, indent=4, ensure_ascii=False)
        print(result_search)

    except Exception as e:
        logger.error(f"Ошибка чтения файла {e}")
    return result_search

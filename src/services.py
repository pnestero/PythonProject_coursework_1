import json
import re
from typing import Any

import pandas as pd
from logger_settings import get_logger
from settings import PATH_XLSX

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
        file = pd.read_excel(file)
        logger.info(f'Файл {file} найден, начинаем работку')

        for index, row in file.iterrows():
            category = str(row["Категория"])
            description = str(row["Описание"])
            if category or description is not None:
                if (re.search(search, category, re.IGNORECASE) or
                        re.search(search, description, re.IGNORECASE)):
                    result_search.append(row.to_dict())
            elif category or description is None:
                print(f"Данные в строке {index} не найдены")

        result_search = json.dumps(result_search, indent=4, ensure_ascii=False)
        print(result_search)

    except Exception as e:
        logger.error(f"Ошибка чтения файла {e}")
    return result_search


if __name__ == "__main__":
    poisk = search(PATH_XLSX, "другое")

import datetime
from typing import Optional

import pandas as pd

from logger_settings import get_logger
from src.decorators import log

logger = get_logger()


@log()
def spending_by_category(transaction_sort: pd.DataFrame, category: str, date: Optional[str] = None) -> pd.DataFrame:
    """
    Фильтрация трат по категориям за 3 месяца
    :param transactions: Файл с транзакциями
    :param category: Сортируемая категория
    :param date: Начальная дата сортировки от которой показаны результаты за 3 месяца
    :return:
    """
    if date is None:
        date = datetime.datetime.now()  # Финишная дата операции
        logger.info("Дата не задана")
    else:
        date = datetime.datetime.strptime(date, "%d.%m.%Y")
        logger.info("Дата задана")

    start_date = date - datetime.timedelta(days=90)  # Стартовая дата операции

    transaction_copy = transaction_sort.copy()

    transaction_copy["Дата платежа"] = pd.to_datetime(transaction_copy["Дата платежа"], format="%d.%m.%Y")
    period_data = transaction_copy[
        (transaction_copy["Дата платежа"] >= start_date) & (transaction_copy["Дата платежа"] <= date)
    ]
    category_data = period_data[period_data["Категория"] == category]
    logger.info(f"Найдено {len(category_data)} записей в категории '{category}'")

    return category_data

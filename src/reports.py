import datetime
from typing import Optional

import pandas as pd

from src.decorators import log

from logger_settings import get_logger
logger = get_logger()

@log()
def spending_by_category(transactions: pd.DataFrame,
                         category: str,
                         date: Optional[str] = None) -> pd.DataFrame:
    """
    Фильтрация трат по категориям за 3 месяца
    :param transactions: Файл с транзакциями
    :param category: Сортируемая категория
    :param date: Начальная дата сортировки от которой показаны результаты за 3 месяца
    :return:
    """
    if date is None:
        date = datetime.datetime.now()  # Финишная дата операции
        logger.error("Дата не задана")
    else:
        date = datetime.datetime.strptime(date, "%d.%m.%Y")
        logger.info("Дата задана")

    start_date = date - datetime.timedelta(days=90)  # Стартовая дата операции

    transaction_sort = pd.read_excel(transactions)
    transaction_sort_copy = transaction_sort.copy()

    transaction_sort_copy['Дата платежа'] = pd.to_datetime(transaction_sort_copy['Дата платежа'],
                                                           format='%d.%m.%Y')
    period_data = transaction_sort_copy[(transaction_sort_copy['Дата платежа'] >= start_date) &
                                        (transaction_sort_copy['Дата платежа'] <= date)]

    category_data = period_data[period_data['Категория'] == category]

    if category_data.empty:
        logger.error("Данные не найдены")
        return pd.DataFrame()
    else:
        logger.info("Данные найдены")
        return category_data


if __name__ == "__main__":
    spending_by_category(r"D:\PythonProject\PythonProject_coursework\data\operations.xlsx",
                         "Пополнения",
                         "21.03.2020")

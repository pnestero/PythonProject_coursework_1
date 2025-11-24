import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Union

import pandas as pd
import requests
from dotenv import load_dotenv

from logger_settings import get_logger
from settings import ROOT_DIR

logger = get_logger()

load_dotenv()
API_KEY = os.getenv("API_KEY")


def greeting(date: str) -> str:
    """
    Функция приветствия в зависимости от времени суток
    :return:
    """

    logger.info("Определяем время суток")
    date_object = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    hour = date_object.hour
    if 0 <= hour <= 6:
        return "Доброй ночи"
    elif 7 <= hour <= 12:
        return "Доброе утро"
    elif 13 <= hour <= 18:
        return "Добрый день"
    else:
        return "Добрый вечер"


def read_xls(file_name) -> Union[None, pd.DataFrame]:
    """
    Чтение файла Excel и получение номера карты и
    :param file_name: расположение файла
    :return: файл DataFrame
    """
    # Проверка на формат файла
    if file_name is None:
        logger.warning("Файл не найден")
        return None
    if not (file_name.endswith(".xlsx") or file_name.endswith(".xls")):  # проверка формата файла (окончание .xlsx)
        logger.warning("Неверный формат файла")
        return None
    try:
        excel_datas = pd.read_excel(file_name)
        return excel_datas
    except Exception as e:
        logger.warning(f"Ошибка файла {e}")
        return None


def data_cards(excel_data: pd.DataFrame) -> list[dict[str, Any]]:
    """
    Получение номера карты, суммы операций, кэшбэка
    :return:
    """
    result_cart_transactions = []

    if not isinstance(excel_data, pd.DataFrame):
        logger.warning("Файл не существует")
        return result_cart_transactions

    selected_columns = excel_data[["Номер карты", "Сумма операции"]]
    filter_sum_operations = selected_columns[selected_columns["Сумма операции"] < 0]

    country_grouped = filter_sum_operations.groupby("Номер карты").agg({"Сумма операции": "sum"})

    for index, row in country_grouped.iterrows():
        card = str(index)[-4:]
        sum_operations = abs(float(row["Сумма операции"]))
        result_dict = {"last_digits": card, "total_spent": sum_operations, "cashback": round(sum_operations / 100, 2)}
        result_cart_transactions.append(result_dict)
    return result_cart_transactions


def top_transactions(excel_data: pd.DataFrame) -> list[dict[str, Any]]:
    """
    Вывод топ 5 транзакций
    :param excel_data:
    :return:
    """
    result_top_transactions = []

    if excel_data is None or excel_data.empty:
        logger.warning("Файл не существует")
        return result_top_transactions

    # Выбираем столбцы
    logger.info("Читаем файл")
    selected_columns = excel_data[["Дата платежа", "Сумма операции с округлением", "Категория", "Описание", "Статус"]]

    # Ищем, где статус = ОК
    status_ok = selected_columns[selected_columns["Статус"] == "OK"]

    # Берем операции по столбцу "Сумма операции с округлением", по модулю
    # "key=abs", по убыванию "ascending=False", первые 5 head(5)
    top_operations = status_ok.sort_values(by="Сумма операции с округлением", key=abs, ascending=False).head(5)
    for index, row in top_operations.iterrows():
        result_transactions = {
            "date": row["Дата платежа"],
            "amount": round((row["Сумма операции с округлением"]), 2),
            "category": row["Категория"],
            "description": row["Описание"],
        }
        result_top_transactions.append(result_transactions)

    return result_top_transactions


def exchange_rate():
    """
    Получает курсы валют из Twelvedata API для списка валют из user_settings.json.
    :return:
    """

    user_settings = Path(ROOT_DIR) / "user_settings.json"
    result = []

    try:
        with open(user_settings, "r", encoding="utf-8") as f:
            data = json.load(f)
        currencies = data.get("user_currencies", [])
    except Exception as e:
        print(f"Ошибка чтения файла: {e}")
        return {"currency_rates": result}

    if not currencies:
        print("В файле настроек нет списка валют.")
        return {"currency_rates": result}

    for curr in currencies:
        try:
            response = requests.get(
                f"https://api.twelvedata.com/time_series?"
                f"apikey={API_KEY}&interval=1min&"
                f"symbol={curr}/RUB&format=JSON",
                timeout=10,
            )
            data = response.json()

            if data.get("status") == "ok" and data.get("values"):
                currency_code = curr.replace("/RUB", "")  # убираем "/RUB"
                latest_rate = float(data["values"][0]["close"])
                formatted_rate = round(latest_rate, 2)
                result.append({"currency": currency_code, "rate": formatted_rate})
            else:
                error_msg = data.get('message', 'Unknown error')
                logger.error(f"Ошибка API для валюты {curr}: {error_msg}")
                return []
            time.sleep(8)

        except Exception as e:
            print(f"Ошибка при запросе для валюты {curr}: {e}")
            # При исключении тоже возвращаем в нужном формате
            currency_code = curr.replace("/RUB", "")
            result.append({"currency": currency_code, "rate": None, "error": str(e)})
    return result


def stock_price():
    """
    Получение курса акций
    :return:
    """
    result = []

    user_settings = Path(ROOT_DIR) / "user_settings.json"

    try:
        with open(user_settings, "r", encoding="utf-8") as f:
            data = json.load(f)
            stocks = data.get("user_stocks", [])
    except Exception as e:
        print(f"Ошибка {e}")
        return []

    for stock in stocks:
        try:
            response = requests.get(
                f"https://api.twelvedata.com/time_series?" f"apikey={API_KEY}&" f"symbol={stock}&interval=1min",
                timeout=10,
            )
            data = response.json()
            if data.get("status") == "ok" and data.get("values"):
                price_str = data["values"][0]["close"]
                price = round(float(price_str), 2)

                result.append({"stock": stock, "price": price})
            else:
                error_msg = data.get('message', 'Unknown error')
                logger.error(f"Ошибка API для акции {stock}: {error_msg}")
                result.append({"stock": stock, "price": None, "error": error_msg})
            time.sleep(8)

        except Exception as e:
            print(f"Ошибка для акции {stock}: {e}")
    return result

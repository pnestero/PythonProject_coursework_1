from datetime import datetime
from typing import Union, Any

import pandas as pd


def greeting(date):
    """
    Функция приветствия в зависимости от времени суток
    :return:
    """
    date_object = datetime.strptime(date, "%Y-%m-%d %H:%M:%S")
    hour = date_object.hour
    if 0 <= hour <= 6:
        return "Доброй ночи"
    elif 7 <= hour <= 12:
        return "Доброе утро"
    elif 13 <= hour <= 18:
        return "Добрый день"
    elif 19 <= hour <= 24:
        return "Добрый вечер"
    return None


def read_xls(file_name) -> Union[None, pd.DataFrame]:
    """
    Чтение файла Excel и получение номера карты и
    :param file_name: расположение файла
    :return:
    """
    # Проверка на формат файла
    if file_name is None:
        return None
    if not (file_name.endswith(".xlsx") or file_name.endswith(".xls")):  # проверка формата файла (окончание .xlsx)
        print('Неверный формат файла')
        return None
    try:
        excel_datas = pd.read_excel(file_name)
        return excel_datas
    except Exception as e:
        print(f"Ошибка файла {e}")
        return None


def data_cards(excel_data: pd.DataFrame) -> list[dict[str, Any]]:
    """
    Получение номера карты, суммы операций, кэшбека
    :return:
    """
    result_cart_transactions = []

    if excel_data is None or excel_data.empty:
        return result_cart_transactions

    selected_columns = excel_data[["Номер карты", "Сумма операции"]]
    filter_sum_operations = selected_columns[selected_columns["Сумма операции"]<0]

    country_grouped = filter_sum_operations.groupby('Номер карты').agg({"Сумма операции": "sum"})

    for index, row in country_grouped.iterrows():
        card = str(index)[-4:]
        sum_operations = abs(float(row["Сумма операции"]))
        result_dict = {"last_digits": card,
                       "total_spent": sum_operations,
                       "cashback": round(sum_operations/100, 2)}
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
        return result_top_transactions

    #Выбираем столбцы
    selected_columns = excel_data[["Дата платежа", "Сумма операции с округлением", "Категория", "Описание", "Статус"]]

    #Ищем, где статус = ОК
    status_ok = selected_columns[selected_columns["Статус"] == "OK"]

    #Берем операции по столбцу "Сумма операции с округлением", по модулю
    # "key=abs", по убыванию "ascending=False", первые 5 head(5)
    top_operations = (status_ok.sort_values(by="Сумма операции с округлением", key=abs, ascending=False).head(5))
    for index, row in top_operations.iterrows():
        result_transactions = {"date": row["Дата платежа"],
                               "amount": row["Сумма операции с округлением"],
                               "category": row["Категория"],
                               "description": row["Описание"]}
        result_top_transactions.append(result_transactions)


    return result_top_transactions


if __name__ == "__main__":
    hi = greeting("2022-02-12 12:12:12")
    test = read_xls(r"D:\PythonProject\PythonProject_coursework\data\operations.xlsx")
    test_card = data_cards(test)
    print(test_card)
    test_top_transactions = top_transactions(test)
    print(test_top_transactions)
import json
from pathlib import Path

from src.utils import data_cards, exchange_rate, greeting, read_xls, stock_price, top_transactions

BASEDIR = Path(__file__).parent.parent.resolve()
file_path = str(BASEDIR / "data" / "operations.xlsx")


def views_home(date: str):
    greetings = greeting(date)  # Приветствие
    data = read_xls(file_path)  # Чтение Excel файла
    cards = data_cards(data)  # Получение номера карты, суммы операций, кэшбека
    top_transaction = top_transactions(data)  # Вывод топ 5 транзакций
    exchange = exchange_rate()  # Получает курсы валют из Twelvedata API для списка валют из user_settings.json.
    stocks = stock_price()  # Получение курса акций
    output_json = {
        "greeting": greetings,
        "cards": cards,
        "top_transactions": top_transaction,
        "currency_rates": exchange,
        "stock_prices": stocks,
    }
    return json.dumps(output_json, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    # Только views_home для отладки
    views = views_home("2022-02-12 23:12:12")
    print("VIEWS_HOME RESULT:")
    print(views)

import json

import pandas as pd

from settings import PATH_XLSX
from src.reports import spending_by_category
from src.services import search
from src.views import views_home

if __name__ == "__main__":
    views = views_home("2022-02-12 23:12:12")
    print(views)

    search_transactions = search(PATH_XLSX, "другое")
    transactions_df = pd.read_excel(r"D:\PythonProject\PythonProject_coursework\data\operations.xlsx")
    result = spending_by_category(transactions_df, "Пополнения", "21.03.2020")
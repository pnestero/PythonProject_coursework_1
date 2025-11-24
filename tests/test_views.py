import json
from unittest.mock import patch

from src.views import views_home


@patch("src.views.stock_price")
@patch("src.views.exchange_rate")
def test_main_view_output(mock_exchange_rate, mock_stock_price):

    mock_stock_price.return_value = [{"stock": "AAPL", "price": 150.0}, {"stock": "GOOGL", "price": 2500.0}]
    mock_exchange_rate.return_value = [{"currency": "USD", "rate": 73.0}, {"currency": "EUR", "rate": 86.0}]

    result = views_home("2021-12-31 16:00:00")

    result_dict = json.loads(result)

    assert isinstance(result_dict, dict)
    assert isinstance(result_dict["greeting"], str)
    assert isinstance(result_dict["cards"], list)
    assert isinstance(result_dict["top_transactions"], list)
    assert result_dict["currency_rates"] == mock_exchange_rate.return_value
    assert result_dict["stock_prices"] == mock_stock_price.return_value

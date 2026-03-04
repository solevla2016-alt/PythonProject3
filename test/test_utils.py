import pytest
import pandas as pd
from src import utils
from io import BytesIO
from unittest.mock import patch





@pytest.fixture
def sample_df():
    data = {
        "Дата операции": ["01.03.2026 00:00:00", "15.03.2026 12:00:00", "28.03.2026 18:30:00"],
        "Сумма": [100, 200, 300]
    }
    return pd.DataFrame(data)

@pytest.mark.parametrize(
    "date_str,expected_count",
    [
        ("2026-03-15 23:59:59", 2),
        ("2026-03-28 23:59:59", 3),
        ("2026-03-01 23:59:59", 1),
    ]
)
def test_filter_transactions_by_date(sample_df, date_str, expected_count):
    filtered = utils.filter_transactions_by_date(sample_df.copy(), date_str)
    assert len(filtered) == expected_count

@pytest.mark.parametrize(
    "amount,expected",
    [
        (100, 1.0),
        (250, 2.5),
        (0, 0.0),
        (99, 0.99),
    ]
)
def test_calculate_cashback(amount, expected):
    result = utils.calculate_cashback(amount)
    assert result == expected




def test_load_transactions_from_excel():
    fake_df = pd.DataFrame(
        {
            "Дата операции": ["2026-03-01"],
            "Сумма операции": [100],
        }
    )

    with patch("pandas.read_excel", return_value=fake_df):
        result = utils.load_transactions_from_excel("fake.xlsx")

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 1

def test_get_currency_rates():
    fake_response = {
        "rates": {
            "USD": 1.2,
        }
    }

    with patch("src.utils.requests.get") as mock_get:
        mock_get.return_value.json.return_value = fake_response

        result = utils.get_currency_rates(["USD", "EUR"])

    assert result[0]["currency"] == "USD"
    assert result[0]["rate"] == 1.2
    assert result[1]["currency"] == "EUR"
    assert result[1]["rate"] == 1.0

def test_get_stock_prices():
    fake_api_response = {
        "c": 150.0
    }

    with patch("src.utils.requests.get") as mock_get:
        mock_get.return_value.json.return_value = fake_api_response

        result = utils.get_stock_prices(["AAPL"])

    assert result[0]["stock"] == "AAPL"
    assert result[0]["price"] == 150.0

def test_get_currency_rates_exception():
    with patch("src.utils.requests.get", side_effect=Exception("API error")):
        result = utils.get_currency_rates(["USD"])

    assert isinstance(result, list)

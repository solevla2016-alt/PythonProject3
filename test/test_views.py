import pytest
from src import views
import pandas as pd

@pytest.mark.parametrize(
    "hour, expected_greeting",
    [
        (6, "Доброе утро"),
        (13, "Добрый день"),
        (19, "Добрый вечер"),
        (2, "Доброй ночи"),
    ]
)
def test_get_greeting(hour, expected_greeting):
    assert views.get_greeting(hour) == expected_greeting

def test_main_page(monkeypatch):
    # Мокаем Excel через DataFrame
    df_mock = pd.DataFrame([
        {
            "Дата операции": pd.to_datetime("01.03.2026", dayfirst=True),
            "Сумма операции": 100,
            "Номер карты": "1234567890123456",
            "Сумма платежа": 100,
            "Категория": "Food",
            "Описание": "Lunch"
        }
    ])
    monkeypatch.setattr(views, "load_transactions_from_excel", lambda f: df_mock)
    monkeypatch.setattr(views, "filter_transactions_by_date", lambda df, date_str: df)
    monkeypatch.setattr(views, "calculate_cashback", lambda amount: 1)
    monkeypatch.setattr(views, "get_currency_rates", lambda curr: {"USD": 60})
    monkeypatch.setattr(views, "get_stock_prices", lambda stocks: {"AAPL": 150})

    json_str = views.main_page("2026-03-01 12:00:00", "fake.xlsx")
    import json
    result = json.loads(json_str)
    assert "greeting" in result
    assert "cards" in result
    assert "top_transactions" in result
    assert "currency_rates" in result
    assert "stock_prices" in result
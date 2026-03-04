import pytest
import pandas as pd
from src import reports


@pytest.fixture
def sample_dataframe():
    data = [
        # В пределах 3 месяцев
        {"Дата операции": "2026-01-15", "Категория": "Food", "Сумма операции": 100},
        {"Дата операции": "2026-02-10", "Категория": "Food", "Сумма операции": 200},
        {"Дата операции": "2026-03-05", "Категория": "Food", "Сумма операции": -50},  # отрицательная (игнор)
        {"Дата операции": "2026-03-20", "Категория": "Taxi", "Сумма операции": 300},

        # Старше 3 месяцев (должна игнорироваться)
        {"Дата операции": "2025-09-01", "Категория": "Food", "Сумма операции": 1000},
    ]

    return pd.DataFrame(data)


def test_spending_by_category_food(sample_dataframe):
    result = reports.spending_by_category(
        transactions=sample_dataframe,
        category="Food",
        date="2026-03-31",
    )

    assert result["category"] == "Food"
    assert result["total_spent"] == 300.0  # 100 + 200


def test_spending_by_category_taxi(sample_dataframe):
    result = reports.spending_by_category(
        transactions=sample_dataframe,
        category="Taxi",
        date="2026-03-31",
    )

    assert result["category"] == "Taxi"
    assert result["total_spent"] == 300.0


def test_spending_by_category_no_results(sample_dataframe):
    result = reports.spending_by_category(
        transactions=sample_dataframe,
        category="Travel",
        date="2026-03-31",
    )

    assert result["category"] == "Travel"
    assert result["total_spent"] == 0.0
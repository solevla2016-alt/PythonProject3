import pytest
import json
from src import services


@pytest.fixture
def sample_transactions():
    return [
        {
            "Дата операции": "01.03.2026",
            "Категория": "Food",
            "Описание": "Lunch",
            "Сумма операции": 95,
        },
        {
            "Дата операции": "02.03.2026",
            "Категория": "Food",
            "Описание": "Dinner",
            "Сумма операции": 150,
        },
        {
            "Дата операции": "10.03.2026",
            "Категория": "Refund",
            "Описание": "Return",
            "Сумма операции": -50,
        },
    ]


# ------------------------
# investment_bank
# ------------------------

@pytest.mark.parametrize(
    "month, limit, expected",
    [
        ("2026-03", 10, 5.0),   # 95 -> 100 (+5), 150 -> 150 (+0)
        ("2026-03", 50, 5.0),   # 95 -> 100 (+5), 150 -> 150 (+0)
        ("2026-04", 100, 0.0),  # нет транзакций в апреле
    ],
)
def test_investment_bank(sample_transactions, month, limit, expected):
    result = services.investment_bank(month, sample_transactions, limit)
    assert result == expected


# ------------------------
# simple_search
# ------------------------

@pytest.mark.parametrize(
    "query, expected_count",
    [
        ("Lunch", 1),
        ("food", 2),
        ("taxi", 0),
        ("dinner", 1),
        ("refund", 1),
        ("nonexistent", 0),
    ],
)
def test_simple_search(sample_transactions, query, expected_count):
    result_json = services.simple_search(query, sample_transactions)
    result = json.loads(result_json)
    assert len(result) == expected_count
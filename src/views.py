import json
import logging
from datetime import datetime
from typing import Any, Dict

from src.utils import (calculate_cashback, filter_transactions_by_date,
                       get_currency_rates, get_stock_prices,
                       load_transactions_from_excel)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_greeting(hour: int) -> str:
    """
    Возвращает приветствие в зависимости от времени суток.
    """
    if 5 <= hour < 12:
        return "Доброе утро"
    if 12 <= hour < 18:
        return "Добрый день"
    if 18 <= hour < 23:
        return "Добрый вечер"
    return "Доброй ночи"


def main_page(date_str: str, file_path: str) -> str:
    """
    Формирует JSON-ответ для страницы «Главная».

    :param date_str: дата и время в формате YYYY-MM-DD HH:MM:SS
    :param file_path: путь к Excel-файлу
    :return: JSON-строка
    """
    df = load_transactions_from_excel(file_path)
    filtered_df = filter_transactions_by_date(df, date_str)

    date_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    greeting = get_greeting(date_obj.hour)

    # === Блок по картам ===
    cards_data = []
    grouped = (
        filtered_df[filtered_df["Сумма операции"] > 0]
        .groupby("Номер карты")["Сумма операции"]
        .sum()
    )

    for card, total in grouped.items():
        cards_data.append(
            {
                "last_digits": str(card)[-4:],
                "total_spent": round(float(total), 2),
                "cashback": calculate_cashback(float(total)),
            }
        )

    # === Топ-5 транзакций ===
    top_transactions_df = filtered_df.sort_values(
        by="Сумма платежа", ascending=False
    ).head(5)

    top_transactions = []
    for _, row in top_transactions_df.iterrows():
        top_transactions.append(
            {
                "date": row["Дата операции"].strftime("%d.%m.%Y"),
                "amount": float(row["Сумма платежа"]),
                "category": row["Категория"],
                "description": row["Описание"],
            }
        )

    user_currencies = ["USD", "EUR"]
    user_stocks = ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]

    currency_rates = get_currency_rates(user_currencies)
    stock_prices = get_stock_prices(user_stocks)

    user_currencies = ["USD", "EUR"]
    user_stocks = ["AAPL", "AMZN", "GOOGL", "MSFT", "TSLA"]

    currency_rates = get_currency_rates(user_currencies)
    stock_prices = get_stock_prices(user_stocks)

    result: Dict[str, Any] = {
        "greeting": greeting,
        "cards": cards_data,
        "top_transactions": top_transactions,
        "currency_rates": currency_rates,
        "stock_prices": stock_prices,
    }

    logger.info("Главная страница успешно сформирована")

    return json.dumps(result, ensure_ascii=False, indent=4)

import logging
import os
from datetime import datetime

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_transactions_from_excel(file_path: str) -> pd.DataFrame:
    """
    Загружает транзакции из Excel-файла.
    """
    try:
        df = pd.read_excel(file_path)
        logger.info("Файл успешно загружен")
        return df
    except Exception as e:
        logger.error(f"Ошибка загрузки файла: {e}")
        raise


def filter_transactions_by_date(df: pd.DataFrame, date_str: str) -> pd.DataFrame:
    """
    Фильтрует транзакции с начала месяца по указанную дату (сравниваются только даты, без времени).
    """
    date = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
    start_of_month = date.replace(day=1)

    df["Дата операции"] = pd.to_datetime(
        df["Дата операции"], dayfirst=True
    ).dt.normalize()

    start_of_month = start_of_month.replace(hour=0, minute=0, second=0, microsecond=0)
    date = date.replace(hour=0, minute=0, second=0, microsecond=0)

    filtered_df = df[
        (df["Дата операции"] >= start_of_month) & (df["Дата операции"] <= date)
    ]

    return filtered_df


def calculate_cashback(total_spent: float) -> float:
    """
    Рассчитывает кешбэк (1 рубль на каждые 100 рублей).
    """
    return round(total_spent / 100, 2)


def get_currency_rates(currencies: list[str]) -> list[dict]:
    """
    Получает курсы валют через Frankfurter API.
    Базовая валюта — EUR.
    """
    result = []

    try:
        symbols = ",".join([c for c in currencies if c != "EUR"])

        response = requests.get(f"https://api.frankfurter.app/latest?to={symbols}")
        data = response.json()
        rates = data.get("rates", {})

        for currency in currencies:
            if currency == "EUR":
                rate = 1.0
            else:
                rate = rates.get(currency)

            result.append(
                {
                    "currency": currency,
                    "rate": round(float(rate), 4) if rate else None,
                }
            )

    except Exception as e:
        logger.error(f"Ошибка получения курсов валют: {e}")

    return result


def get_stock_prices(stocks: list[str]) -> list[dict]:
    """
    Получает цены акций через API Finnhub.
    """
    api_key = os.getenv("STOCK_API_KEY")
    result = []

    for stock in stocks:
        try:
            response = requests.get(
                f"https://finnhub.io/api/v1/quote?symbol={stock}&token={api_key}"
            )
            data = response.json()
            price = data.get("c")

            result.append(
                {
                    "stock": stock,
                    "price": round(float(price), 2) if price else None,
                }
            )

        except Exception as e:
            logger.error(f"Ошибка получения акции {stock}: {e}")

    return result

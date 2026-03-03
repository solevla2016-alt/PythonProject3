import json
import logging
from datetime import datetime
from functools import wraps
from typing import Optional, Callable

import pandas as pd


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def report_saver(filename: Optional[str] = None) -> Callable:
    """
    Декоратор для сохранения отчета в файл.

    Если имя файла не передано, создаётся файл с текущей датой.
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)

            file_name = (
                filename
                if filename
                else f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            )

            try:
                with open(file_name, "w", encoding="utf-8") as f:
                    json.dump(result, f, ensure_ascii=False, indent=4)
                logger.info(f"Отчет сохранён в файл {file_name}")
            except Exception as e:
                logger.error(f"Ошибка записи отчета: {e}")

            return result

        return wrapper

    return decorator


@report_saver()
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> dict:
    """
    Возвращает траты по заданной категории за последние 3 месяца.

    :param transactions: DataFrame с транзакциями
    :param category: название категории
    :param date: дата отсчета (YYYY-MM-DD), по умолчанию текущая
    :return: словарь с суммой трат
    """
    if date:
        end_date = datetime.strptime(date, "%Y-%m-%d")
    else:
        end_date = datetime.now()

    start_date = end_date - pd.DateOffset(months=3)

    transactions["Дата операции"] = pd.to_datetime(
        transactions["Дата операции"]
    )

    filtered = transactions[
        (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= end_date)
        & (transactions["Категория"] == category)
        & (transactions["Сумма операции"] > 0)
    ]

    total_spent = filtered["Сумма операции"].sum()

    logger.info(
        f"Траты по категории {category} за последние 3 месяца: {total_spent}"
    )

    return {
        "category": category,
        "total_spent": round(float(total_spent), 2),
    }
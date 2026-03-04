import logging
from datetime import datetime
from functools import wraps
from typing import Any, Callable, Dict, Optional, ParamSpec, TypeVar

import pandas as pd

# Настройка логгера
logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

# Типовые переменные для декоратора
P = ParamSpec("P")
R = TypeVar("R")


def report_saver() -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Декоратор для сохранения отчётов.
    Просто оборачивает функцию и возвращает результат без изменения типов.
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            result = func(*args, **kwargs)
            # Здесь можно добавить логику сохранения отчёта, если нужно
            return result

        return wrapper

    return decorator


@report_saver()
def spending_by_category(
    transactions: pd.DataFrame,
    category: str,
    date: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Возвращает траты по заданной категории за последние 3 месяца.

    :param transactions: DataFrame с транзакциями
    :param category: название категории
    :param date: дата отсчета (YYYY-MM-DD), по умолчанию текущая
    :return: словарь с суммой трат
    """
    # Определяем даты
    if date:
        end_date = datetime.strptime(date, "%Y-%m-%d")
    else:
        end_date = datetime.now()

    start_date = end_date - pd.DateOffset(months=3)

    # Преобразуем колонку в datetime
    transactions["Дата операции"] = pd.to_datetime(transactions["Дата операции"])

    # Фильтруем транзакции
    filtered = transactions[
        (transactions["Дата операции"] >= start_date)
        & (transactions["Дата операции"] <= end_date)
        & (transactions["Категория"] == category)
        & (transactions["Сумма операции"] > 0)
    ]

    total_spent = filtered["Сумма операции"].sum()

    logger.info(f"Траты по категории {category} за последние 3 месяца: {total_spent}")

    return {
        "category": category,
        "total_spent": round(float(total_spent), 2),
    }

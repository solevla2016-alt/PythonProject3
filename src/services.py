import json
import logging
from datetime import datetime
from typing import List, Dict, Any


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def investment_bank(
    month: str,
    transactions: List[Dict[str, Any]],
    limit: int,
) -> float:
    """
    Рассчитывает сумму, которую можно отложить в «Инвесткопилку».

    :param month: месяц в формате 'YYYY-MM'
    :param transactions: список транзакций
    :param limit: шаг округления (10, 50, 100)
    :return: сумма накоплений
    """
    total_saved = 0.0

    for transaction in transactions:
        try:
            transaction_date = datetime.strptime(
                transaction["Дата операции"], "%Y-%m-%d"
            )
            transaction_month = transaction_date.strftime("%Y-%m")

            if transaction_month != month:
                continue

            amount = float(transaction["Сумма операции"])

            if amount <= 0:
                continue

            rounded_amount = (
                (int(amount / limit) + (amount % limit > 0)) * limit
            )
            difference = rounded_amount - amount

            total_saved += difference

        except Exception as e:
            logger.error(f"Ошибка обработки транзакции: {e}")

    logger.info(f"Сумма накоплений за {month}: {total_saved}")
    return round(total_saved, 2)


def simple_search(
    query: str,
    transactions: List[Dict[str, Any]],
) -> str:
    """
    Выполняет поиск по категории и описанию транзакций.

    :param query: строка поиска
    :param transactions: список транзакций
    :return: JSON-строка с найденными транзакциями
    """
    query_lower = query.lower()

    result = list(
        filter(
            lambda t: query_lower in str(t.get("Описание", "")).lower()
            or query_lower in str(t.get("Категория", "")).lower(),
            transactions,
        )
    )

    logger.info(f"Найдено транзакций: {len(result)}")
    return json.dumps(result, ensure_ascii=False, indent=4)
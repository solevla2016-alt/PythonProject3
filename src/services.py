import json
import logging
import math
from datetime import datetime
from typing import Any, Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def investment_bank(
    month: str, transactions: List[Dict[str, Any]], limit: int
) -> float:
    """
    Рассчитывает сумму, которую можно отложить в «Инвесткопилку».
    month: 'YYYY-MM'
    limit: шаг округления
    """
    total_saved = 0.0

    for t in transactions:
        date_str = t.get("Дата операции", "")
        try:
            # Поддержка формата DD.MM.YYYY и YYYY-MM-DD
            if "." in date_str:
                dt = datetime.strptime(date_str, "%d.%m.%Y")
            else:
                dt = datetime.strptime(date_str, "%Y-%m-%d")

            # Только транзакции нужного месяца
            if dt.strftime("%Y-%m") != month:
                continue

            amount = float(t.get("Сумма операции", 0))
            if amount <= 0:
                continue

            # округление до ближайшего limit вверх
            rounded_up = math.ceil(amount / limit) * limit
            total_saved += rounded_up - amount

        except Exception:
            # Игнорируем некорректные данные
            continue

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

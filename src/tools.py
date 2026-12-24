
from src.rag import search_documents
from src.config import ENABLE_RAG
from src import database as db


def tool_schema(name, description, properties, required):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": required,
                "additionalProperties": False
            }
        }
    }


ORDER_ID = {
    "type": "string",
    "description": "Номер заказа, например A-102"
}


TOOLS = [
    tool_schema(
        "list_orders",
        "Получить список заказов текущего покупателя",
        {},
        []
    ),
    tool_schema(
        "get_order",
        "Получить информацию о конкретном заказе",
        {"order_id": ORDER_ID},
        ["order_id"]
    ),
    tool_schema(
        "check_refund",
        "Проверить возможность возврата денежных средств",
        {"order_id": ORDER_ID},
        ["order_id"]
    ),
    tool_schema(
        "request_refund",
        "Подготовить возврат для подтверждения покупателем",
        {
            "order_id": ORDER_ID,
            "reason": {
                "type": "string",
                "description": "Причина возврата"
            }
        },
        ["order_id", "reason"]
    ),
    tool_schema(
        "issue_certificate",
        "Выдать сертификат по запросу покупателя",
        {"order_id": ORDER_ID},
        ["order_id"]
    )
]



if ENABLE_RAG:
    TOOLS.append(
        tool_schema(
            "search_documents",
            "Поиск информации о курсах и правилах магазина. "
            "Не требует email покупателя.",
            {"query": {"type": "string"}},
            ["query"]
        )
    )


def execute_tool(name, arguments, email):
    if ENABLE_RAG and name == "search_documents":
        try:
            return search_documents(arguments["query"])
        except (TypeError, KeyError, AttributeError):
            return {"error": "Некорректный запрос поиска"}

    if not email:
        return {
            "error": "Покупатель должен сообщить свой email"
        }

    functions = {
        "list_orders": db.list_orders,
        "get_order": db.get_order,
        "check_refund": db.check_refund,
        "issue_certificate": db.issue_certificate
    }

    if name not in functions:
        return {"error": "Неизвестный инструмент"}

    try:
        result = functions[name](email=email, **arguments)

        if result is None:
            return {"error": "Заказ не найден"}

        return result

    except (TypeError, ValueError, AttributeError):
        return {"error": "Некорректные параметры инструмента"}

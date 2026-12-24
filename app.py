import streamlit as st

from src.agent import Agent
from src.config import LLM_MODEL

st.set_page_config(
    page_title="CourseSupport AI",
    page_icon="🎓",
    layout="wide"
)

if "agent" not in st.session_state:
    st.session_state.agent = Agent()

if "history" not in st.session_state:
    st.session_state.history = []

agent = st.session_state.agent

with st.sidebar:
    st.title("🎓 CourseSupport AI")

    st.caption("ИИ-агент поддержки онлайн-курсов")

    st.divider()

    st.markdown("### Возможности")
    st.markdown("""
    - Поиск заказов
    - Проверка статуса
    - Информация о курсах
    - Возврат средств
    - Выдача сертификатов
    """)

    st.divider()

    st.markdown("### Техническая информация")
    st.write("Модель:", LLM_MODEL)
    st.write("База данных: SQLite")
    st.write("Поиск по документам: RAG")

    if agent.email:
        st.write("Покупатель:", agent.email)

    if st.button("Новый чат", use_container_width=True):
        st.session_state.agent = Agent()
        st.session_state.history = []
        st.rerun()

    st.caption(
        "Учебное приложение. Используйте только тестовые данные."
    )

st.title("Поддержка онлайн-курсов")

st.caption(
    "Узнайте информацию о курсе, проверьте заказ "
    "или оформите возврат."
)

stats = agent.stats

col1, col2, col3 = st.columns(3)

col1.metric(
    "Время ответа",
    f"{stats.get('seconds', 0):.2f} с"
)

col2.metric(
    "Токены",
    stats.get("total_tokens", 0)
)

col3.metric(
    "Шаги LLM",
    stats.get("steps", 0)
)

if stats:
    with st.expander("Технические детали последнего запроса"):
        st.json(stats)

st.divider()

if not st.session_state.history:
    with st.chat_message("assistant"):
        st.markdown(
            "Здравствуйте! Я агент поддержки магазина "
            "онлайн-курсов. Чем могу помочь?"
        )

for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])


def send_message(text):
    st.session_state.history.append({
        "role": "user",
        "content": text
    })

    try:
        with st.spinner("Агент обрабатывает запрос..."):
            answer = agent.ask(text)

    except Exception:
        answer = (
            "Не удалось обработать запрос. "
            "Проверьте подключение к API и попробуйте снова."
        )

    st.session_state.history.append({
        "role": "assistant",
        "content": answer
    })


if agent.pending_refund:
    pending = agent.pending_refund

    st.warning("Требуется подтверждение возврата")

    st.write("Заказ:", pending["order_id"])
    st.metric("Сумма возврата", f"{pending['amount']} ₽")

    left, right = st.columns(2)

    if left.button(
        "Подтвердить возврат",
        type="primary",
        use_container_width=True
    ):
        send_message(
            "ПОДТВЕРЖДАЮ ВОЗВРАТ " + pending["order_id"]
        )
        st.rerun()

    if right.button(
        "Отменить",
        use_container_width=True
    ):
        send_message("ОТМЕНА")
        st.rerun()

prompt = st.chat_input(
    "Напишите ваш вопрос...",
    disabled=bool(agent.pending_refund)
)

if prompt:
    send_message(prompt)
    st.rerun()

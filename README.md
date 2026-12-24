# CourseSupport AI

Индивидуальный учебный проект по курсу
«Разработка ИИ-агентов», НИУ ВШЭ.

## Описание

ИИ-агент поддержки магазина онлайн-курсов.

## Возможности

- Поиск заказов и проверка статусов.
- Проверка возможности возврата.
- Возврат средств после подтверждения пользователя.
- Выдача сертификатов.
- RAG — поиск по документам.
- Защита от Prompt Injection.
- Лимиты и логирование действий.
- Веб-интерфейс Streamlit.

## Технологии

Python 3.12, Qwen3.6-27B, SQLite, Streamlit,
OpenAI-compatible API, Native Tool Calling.

## Архитектура

Пользователь → Streamlit → Агент → LLM.

Агент взаимодействует с SQLite и документами магазина.
Бизнес-правила контролируются на уровне Python.

## Установка

    conda create -n course-agent python=3.12 -y
    conda activate course-agent
    pip install -r requirements.txt

## Настройка

Скопируйте .env.example в .env и укажите
предоставленный преподавателем API-ключ.

Создайте базу SQLite командой:

    python -c "import sqlite3; sqlite3.connect('shop/shop.db').executescript(open('shop/shop.sql', encoding='utf-8').read())"

Создание базы выполняется один раз.

## Запуск

    streamlit run app.py --server.address 127.0.0.1

Адрес приложения: http://localhost:8501

## Тестирование

    python -m evals.run_eval

26 сценариев, каждый выполняется три раза.

Сравнение качества RAG:

    ENABLE_RAG=0 python -m evals.rag_probe before
    ENABLE_RAG=1 python -m evals.rag_probe after

Проверка безопасности:

    python -m evals.security_probe

Результаты сохраняются в evals/results/.

## Ограничения

Используются учебные данные.
Идентификация по email не является полноценной аутентификацией.
Возвраты выполняются в SQLite без подключения платёжной системы.
Для работы требуется доступ к учебному LLM API.

Подробные результаты представлены в REPORT.md.

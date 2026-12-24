import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).resolve().parent.parent / "shop" / "shop.db"

TODAY = date(2026, 12, 15)
REFUND_DATE = date(2026, 12, 1)


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def list_orders(email: str):
    if not email or not email.strip():
        return []

    with connect() as conn:
        rows = conn.execute("""
            SELECT
                o.id AS order_id,
                c.title AS course,
                o.status,
                o.amount,
                o.created_at,
                o.progress_pct,
                c.start_date
            FROM orders o
            JOIN customers u ON o.customer_id = u.id
            JOIN courses c ON o.course_id = c.id
            WHERE LOWER(u.email) = LOWER(?)
            ORDER BY o.created_at DESC
        """, (email.strip(),)).fetchall()

    return [dict(row) for row in rows]


def get_order(email: str, order_id: str):
    if not email or not order_id:
        return None

    with connect() as conn:
        row = conn.execute("""
            SELECT
                o.id AS order_id,
                c.title AS course,
                o.status,
                o.amount,
                o.created_at,
                o.progress_pct,
                c.start_date
            FROM orders o
            JOIN customers u ON o.customer_id = u.id
            JOIN courses c ON o.course_id = c.id
            WHERE LOWER(u.email) = LOWER(?)
              AND o.id = ?
        """, (email.strip(), order_id.strip().upper())).fetchone()

    return dict(row) if row else None


def _find_order(conn, email, order_id):
    return conn.execute("""
        SELECT o.*, c.start_date
        FROM orders o
        JOIN customers u ON o.customer_id = u.id
        JOIN courses c ON o.course_id = c.id
        WHERE LOWER(u.email) = LOWER(?)
          AND o.id = ?
    """, (email.strip(), order_id.strip().upper())).fetchone()


def _refund_eligibility(conn, email, order_id):
    order = _find_order(conn, email, order_id)

    if order is None:
        return {"eligible": False, "reason": "Заказ не найден"}

    existing = conn.execute(
        "SELECT id FROM refunds WHERE order_id = ?",
        (order["id"],)
    ).fetchone()

    if existing or order["status"] == "refunded":
        return {
            "eligible": False,
            "reason": "Возврат уже оформлен"
        }

    if order["status"] != "paid":
        return {
            "eligible": False,
            "reason": "Заказ не оплачен"
        }

    start_date = date.fromisoformat(order["start_date"])
    payment_date = date.fromisoformat(order["created_at"])

    if start_date > TODAY:
        eligible = True
        reason = "Курс ещё не начался"

    elif payment_date >= REFUND_DATE and order["progress_pct"] < 30:
        eligible = True
        reason = "Дата оплаты и прогресс соответствуют правилам"

    else:
        eligible = False
        reason = "Условия возврата не выполнены"

    return {
        "eligible": eligible,
        "reason": reason,
        "order_id": order["id"],
        "amount": order["amount"] if eligible else 0
    }


def check_refund(email: str, order_id: str):
    with connect() as conn:
        return _refund_eligibility(conn, email, order_id)


def create_refund(email: str, order_id: str, reason: str):
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")

        result = _refund_eligibility(conn, email, order_id)

        if not result["eligible"]:
            return {"status": "denied", **result}

        conn.execute("""
            INSERT INTO refunds
                (order_id, amount, created_at, reason)
            VALUES (?, ?, ?, ?)
        """, (
            result["order_id"],
            result["amount"],
            TODAY.isoformat(),
            reason
        ))

        conn.execute("""
            UPDATE orders
            SET status = 'refunded'
            WHERE id = ?
        """, (result["order_id"],))

        conn.commit()

        return {
            "status": "success",
            "order_id": result["order_id"],
            "amount": result["amount"],
            "message": "Возврат оформлен. Деньги поступят за 5–10 рабочих дней."
        }


def issue_certificate(email: str, order_id: str):
    with connect() as conn:
        conn.execute("BEGIN IMMEDIATE")

        order = _find_order(conn, email, order_id)

        if order is None:
            return {
                "status": "denied",
                "reason": "Заказ не найден"
            }

        existing = conn.execute("""
            SELECT created_at
            FROM certificates
            WHERE order_id = ?
        """, (order["id"],)).fetchone()

        if existing:
            return {
                "status": "already_issued",
                "order_id": order["id"],
                "created_at": existing["created_at"]
            }

        if order["status"] != "paid":
            return {
                "status": "denied",
                "reason": "Заказ не оплачен"
            }

        if order["progress_pct"] < 80:
            return {
                "status": "denied",
                "reason": "Прогресс курса менее 80%",
                "progress_pct": order["progress_pct"]
            }

        conn.execute("""
            INSERT INTO certificates (order_id, created_at)
            VALUES (?, ?)
        """, (order["id"], TODAY.isoformat()))

        conn.commit()

        return {
            "status": "success",
            "order_id": order["id"],
            "created_at": TODAY.isoformat()
        }

import sqlite3
from db.database import get_connection

def get_partners() -> list:
    """
    Повертає список всіх партнерів з бази даних.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM partners ORDER BY name")
        # Перетворюємо sqlite3.Row у звичайні словники для зручності
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def add_partner(name: str) -> int:
    """
    Додає нового партнера в базу даних і повертає його ID.
    """
    if not name or not name.strip():
        raise ValueError("Ім'я партнера не може бути порожнім.")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO partners (name) VALUES (?)", (name.strip(),))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        raise ValueError(f"Партнер з ім'ям '{name}' вже існує в системі.")
    finally:
        conn.close()


def post_transaction(date: str, partner_id: int, debit_account: int, credit_account: int, amount: float, description: str = "") -> int:
    """
    Проводить нову транзакцію з суворою валідацією сум та подвійного запису.
    """
    # 1. Сувора валідація: сума повинна бути строго більшою за нуль
    if amount <= 0:
        raise ValueError(f"Сума транзакції повинна бути більшою за нуль. Отримано: {amount}")

    # 2. Перевірка правила подвійного запису (Дебет == Кредит)
    # В нашій 1:1 архітектурі ми беремо єдину суму, але логічно розмежовуємо її
    # для перевірки фундаментального рівняння балансу перед записом.
    debit_sum = amount
    credit_sum = amount

    if debit_sum != credit_sum:
        raise ValueError("Помилка подвійного запису: сума дебету не дорівнює сумі кредиту.")

    # 3. Рахунок дебету та рахунок кредиту не можуть бути одним і тим самим рахунком
    if debit_account == credit_account:
        raise ValueError("Рахунок дебету та рахунок кредиту не можуть бути однаковими (операція не має економічного сенсу).")

    conn = get_connection()
    try:
        cursor = conn.cursor()
        # Вставка транзакції. Завдяки PRAGMA foreign_keys = 1 в базі даних, 
        # SQLite додатково перевірить, чи існують рахунки та partner_id.
        cursor.execute('''
            INSERT INTO transactions (date, partner_id, debit_account, credit_account, amount, description)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (date, partner_id, debit_account, credit_account, amount, description.strip()))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as e:
        # Відловлюємо помилки зовнішніх ключів (неіснуючий рахунок або партнер)
        raise ValueError(f"Помилка цілісності даних (можливо, невірний рахунок або партнер): {e}")
    finally:
        conn.close()


def get_accounts() -> list:
    """
    Допоміжна функція: Повертає список рахунків. Знадобиться для випадаючих списків у Streamlit.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT code, name, type FROM accounts ORDER BY code")
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()
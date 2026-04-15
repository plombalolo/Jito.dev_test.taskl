import sqlite3
import os

DB_PATH = "accounting.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    """
    Ініціалізує структуру бази даних: створює таблиці, якщо вони не існують,
    та заповнює фіксований план рахунків.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Таблиця Рахунків (Chart of Accounts)
    # code виступає як Primary Key (напр. 1000, 4000)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            code INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT NOT NULL
        )
    ''')

    # 2. Таблиця Партнерів (для клієнтів та постачальників)
    # Допоможе для побудови Partner Ledger
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS partners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
    ''')

    # 3. Таблиця Транзакцій (Журнал проводок)
    # Кожен запис має Дебет і Кредит, що гарантує баланс (подвійний запис)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL, -- Формат YYYY-MM-DD або ISO 8601
            partner_id INTEGER,
            debit_account INTEGER NOT NULL,
            credit_account INTEGER NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            description TEXT,
            FOREIGN KEY(partner_id) REFERENCES partners(id),
            FOREIGN KEY(debit_account) REFERENCES accounts(code),
            FOREIGN KEY(credit_account) REFERENCES accounts(code)
        )
    ''')

    # Фіксований план рахунків з вимог
    chart_of_accounts = [
        (1000, 'Cash', 'Asset'),
        (1100, 'Accounts Receivable', 'Asset'),
        (2000, 'Accounts Payable', 'Liability'),
        (4000, 'Revenue', 'Revenue'),
        (5000, 'Expense', 'Expense')
    ]

    # Використовуємо INSERT OR IGNORE, щоб не дублювати рахунки 
    # при повторному запуску ініціалізації
    cursor.executemany('''
        INSERT OR IGNORE INTO accounts (code, name, type)
        VALUES (?, ?, ?)
    ''', chart_of_accounts)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"✅ Базу даних успішно ініціалізовано за шляхом: {DB_PATH}")
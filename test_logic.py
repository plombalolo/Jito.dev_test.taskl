from domain.accounting import add_partner, post_transaction

try:
    # 1. Створюємо клієнта
    client_id = add_partner("ТОВ Роги і Копита", "Customer")
    print(f"Створено клієнта з ID: {client_id}")

    # 2. Проводимо продаж послуги (Дебет 1100 'AR' / Кредит 4000 'Revenue')
    # Припустимо, ми надали послуг на 500
    entries_sale = [
        {'account': 1100, 'debit': 500.0, 'credit': 0.0},
        {'account': 4000, 'debit': 0.0, 'credit': 500.0}
    ]
    tx_id = post_transaction("2024-01-10", "Надання IT послуг", client_id, entries_sale)
    print(f"Успішно проведено транзакцію продажу. ID: {tx_id}")

    # 3. Перевіримо, чи спрацює валідатор, якщо Дебет не дорівнює Кредиту
    entries_error = [
        {'account': 1000, 'debit': 100.0, 'credit': 0.0},
        {'account': 1100, 'debit': 0.0, 'credit': 90.0} # Помилка в сумі
    ]
    post_transaction("2024-01-11", "Оплата з помилкою", client_id, entries_error)

except Exception as e:
    print(f"Очікувана помилка або збій: {e}")
import streamlit as st
import datetime
from domain import accounting

def render():
    st.title("Введення операцій")
    
    # Розділення на вкладки згідно з вимогами
    tab_transaction, tab_partner = st.tabs(["📝 Нова транзакція", "🤝 Новий партнер"])
    
    # --- Вкладка 1: Створення транзакції ---
    with tab_transaction:
        st.subheader("Створити бухгалтерський запис")
        
        # Динамічно підтягуємо дані з БД
        accounts = accounting.get_accounts()
        partners = accounting.get_partners()
        
        if not accounts:
            st.error("Помилка: План рахунків порожній. Перевірте ініціалізацію БД.")
            return
            
        if not partners:
            st.warning("В системі ще немає партнерів. Спочатку додайте партнера у вкладці поруч.")
        else:
            # Використовуємо st.form, щоб уникнути перезавантаження сторінки при кожному кліку
            with st.form("transaction_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                
                with col1:
                    date = st.date_input("Дата", datetime.date.today())
                    
                    # Селектбокс для партнера
                    selected_partner = st.selectbox(
                        "Партнер", 
                        options=partners,
                        format_func=lambda p: p['name'] # Показуємо ім'я, але selected_partner буде словником
                    )
                    
                    amount = st.number_input("Сума", min_value=0.01, step=10.0, format="%.2f")

                with col2:
                    # Селектбокс для рахунку Дебету
                    debit_account = st.selectbox(
                        "Рахунок Дебету (Отримує/Збільшується)", 
                        options=accounts,
                        format_func=lambda a: f"{a['code']} — {a['name']}"
                    )
                    
                    # Селектбокс для рахунку Кредиту
                    credit_account = st.selectbox(
                        "Рахунок Кредиту (Віддає/Зменшується)", 
                        options=accounts,
                        format_func=lambda a: f"{a['code']} — {a['name']}"
                    )
                
                description = st.text_input("Опис операції (необов'язково)")
                
                submitted = st.form_submit_button("Провести транзакцію", type="primary")
                
                if submitted:
                    try:
                        # Передаємо ID партнера та коди рахунків у доменну логіку
                        tx_id = accounting.post_transaction(
                            date=date.strftime("%Y-%m-%d"),
                            partner_id=selected_partner['id'],
                            debit_account=debit_account['code'],
                            credit_account=credit_account['code'],
                            amount=amount,
                            description=description
                        )
                        st.success(f"Транзакцію успішно проведено! (ID запису: {tx_id})")
                    except ValueError as e:
                        # Відловлюємо помилки валідації (наприклад, Дебет == Кредит)
                        st.error(f"Помилка валідації: {e}")
                    except Exception as e:
                        st.error(f"Неочікувана помилка: {e}")


    # --- Вкладка 2: Створення партнера ---
    with tab_partner:
        st.subheader("Додати нового клієнта або постачальника")
        
        with st.form("partner_form", clear_on_submit=True):
            partner_name = st.text_input("Ім'я / Назва компанії")
            
            partner_submitted = st.form_submit_button("Зберегти партнера")
            
            if partner_submitted:
                try:
                    partner_id = accounting.add_partner(partner_name)
                    st.success(f"Партнера '{partner_name}' успішно додано!")
                    # Щоб оновити список партнерів у першій вкладці, робимо легкий ререндер
                    st.rerun() 
                except ValueError as e:
                    st.error(str(e))
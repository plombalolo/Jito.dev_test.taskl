import streamlit as st
import pandas as pd
from domain.accounting import get_pnl_data, get_partner_ledger, get_partners

def render_reports_view():
    st.title("Звіти та Аналітика")

    tab_pnl, tab_ledger = st.tabs(["📊 Profit & Loss (P&L)", "📖 Книга партнерів (Ledger)"])

    # --- Вкладка: Profit & Loss ---
    with tab_pnl:
        st.subheader("Звіт про прибутки та збитки")
        pnl_data = get_pnl_data()
        
        if not pnl_data:
            st.info("Ще немає операцій з доходами або витратами.")
        else:
            revenue = 0.0
            expense = 0.0
            
            for row in pnl_data:
                # Дохід (Revenue - 4000) зазвичай збільшується по Кредиту
                if row['code'] == 4000:
                    revenue = row['total_credit'] - row['total_debit']
                # Витрати (Expense - 5000) зазвичай збільшуються по Дебету
                elif row['code'] == 5000:
                    expense = row['total_debit'] - row['total_credit']
            
            net_profit = revenue - expense

            # Візуалізуємо метрики
            col1, col2, col3 = st.columns(3)
            col1.metric("Загальний дохід (Revenue)", f"${revenue:,.2f}")
            col2.metric("Загальні витрати (Expense)", f"${expense:,.2f}")
            col3.metric("Чистий прибуток (Net Profit)", f"${net_profit:,.2f}", 
                        delta=f"${net_profit:,.2f}", 
                        delta_color="normal" if net_profit >= 0 else "inverse")

    # --- Вкладка: Partner Ledger ---
    with tab_ledger:
        st.subheader("Взаєморозрахунки з партнерами")
        partners = get_partners()
        
        if not partners:
            st.warning("Немає доданих партнерів.")
        else:
            partner_options = {p['name']: p['id'] for p in partners}
            selected_partner_name = st.selectbox("Оберіть партнера", options=list(partner_options.keys()))
            
            if selected_partner_name:
                p_id = partner_options[selected_partner_name]
                ledger_data = get_partner_ledger(p_id)
                
                if not ledger_data:
                    st.info(f"Немає транзакцій для партнера '{selected_partner_name}'.")
                else:
                    df = pd.DataFrame(ledger_data)
                    # Форматуємо таблицю для красивого відображення
                    df.columns = ["Дата", "Опис", "Код Рахунку", "Назва Рахунку", "Дебет", "Кредит"]
                    st.dataframe(df, use_container_width=True)

                    # Підрахунок балансу (Receivables vs Payables)
                    ar_balance = df[df['Код Рахунку'] == 1100]['Дебет'].sum() - df[df['Код Рахунку'] == 1100]['Кредит'].sum()
                    ap_balance = df[df['Код Рахунку'] == 2000]['Кредит'].sum() - df[df['Код Рахунку'] == 2000]['Дебет'].sum()

                    st.markdown("### Поточний баланс партнера:")
                    col1, col2 = st.columns(2)
                    col1.metric("Борг клієнта перед нами (AR - 1100)", f"${ar_balance:,.2f}")
                    col2.metric("Наш борг постачальнику (AP - 2000)", f"${ap_balance:,.2f}")
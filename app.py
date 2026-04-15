import streamlit as st
from db.database import init_db
from views import entries_view
# Інші в'юшки додамо пізніше
# from views import journal_view, pnl_view, ledger_view

# Налаштування сторінки (має бути першою командою Streamlit)
st.set_page_config(page_title="Міні-Бухгалтерія", page_icon="📊", layout="centered")

# Ініціалізація бази даних при запуску додатку
@st.cache_resource
def setup_database():
    init_db()

setup_database()

def main():
    st.sidebar.title("Навігація")
    
    # Бокове меню для вибору екранів
    menu_options = {
        "Введення операцій": entries_view.render,
        "Журнал транзакцій": lambda: st.info("Екран в розробці..."), # Заглушка
        "Звіт P&L": lambda: st.info("Екран в розробці..."),          # Заглушка
        "Книга партнерів": lambda: st.info("Екран в розробці...")    # Заглушка
    }
    
    selection = st.sidebar.radio("Перейти до:", list(menu_options.keys()))
    
    # Виклик відповідної функції-рендера з обраного файлу
    menu_options[selection]()

if __name__ == "__main__":
    main()
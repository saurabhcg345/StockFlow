from modules.products import show_products
from modules.categories import show_categories
from modules.stock_in import show_stock_in
from modules.stock_out import show_stock_out
from modules.transactions import show_transactions
from modules.dashboard import show_dashboard
from modules.suppliers import show_suppliers
import streamlit as st

from database import initialize_database

st.set_page_config(
    page_title="StockFlow",
    page_icon="📦",
    layout="wide"
)

st.markdown("""
<style>

/* Sidebar background */
[data-testid="stSidebar"] {
    background-color: #172033;
}

/* Sidebar text */
[data-testid="stSidebar"] * {
    color: #FFFFFF;
}

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    border-color: #334155;
}

/* Main page background */
.stApp {
    background-color: #F4F7FB;
}

</style>
""", unsafe_allow_html=True)

initialize_database()

# SIDEBAR
st.sidebar.markdown("""
    <div style="padding: 10px 0 20px 0;">
        <h1 style="color: white; font-size: 28px; margin-bottom: 0;">
            📦 StockFlow
        </h1>
        <p style="color: #94A3B8; font-size: 13px;">
            Inventory Management System
        </p>
    </div>
""", unsafe_allow_html=True)

st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
    "Dashboard",
    "Products",
    "Categories",
    "Suppliers",
    "Stock In",
    "Stock Out",
    "Transactions"
]
)

# MAIN CONTENT
st.title(f"📦 {page}")

if page == "Dashboard":
    show_dashboard()

elif page == "Products":
    show_products()

elif page == "Categories":
    show_categories()
elif page == "Suppliers":
    show_suppliers()

elif page == "Stock In":
    show_stock_in()

elif page == "Stock Out":
    show_stock_out()

elif page == "Transactions":
    show_transactions()


import streamlit as st
import pandas as pd

from database import get_connection


def show_dashboard():

    st.markdown("""
        <style>
        div[data-testid="stMetric"] {
            background-color: white;
            border: 1px solid #E5EAF2;
            padding: 20px 18px;
            border-radius: 14px;
            box-shadow: 0 3px 12px rgba(0, 0, 0, 0.05);
        }

        div[data-testid="stMetricLabel"] {
            color: #64748B;
            font-size: 14px;
            font-weight: 600;
        }

        div[data-testid="stMetricValue"] {
            color: #172033;
            font-size: 28px;
            font-weight: 700;
        }
        </style>
    """, unsafe_allow_html=True)


    st.subheader("📊 Inventory Overview")
    st.caption("Monitor your inventory performance and stock activity.")

    with get_connection() as conn:

        metrics = conn.execute("""
            SELECT
                COUNT(*) AS total_products,
                COALESCE(SUM(current_stock), 0) AS total_units,
                COALESCE(SUM(current_stock * purchase_price), 0)
                    AS inventory_value
            FROM products
        """).fetchone()

        low_stock = conn.execute("""
            SELECT COUNT(*) AS total
            FROM products
            WHERE current_stock <= reorder_level
        """).fetchone()

        low_stock_products = conn.execute("""
            SELECT
                product_name,
                current_stock,
                reorder_level,
                unit
            FROM products
            WHERE current_stock <= reorder_level
            ORDER BY current_stock ASC
        """).fetchall()

        recent_transactions = conn.execute("""
            SELECT
                p.product_name,
                t.transaction_type,
                t.quantity,
                p.unit,
                t.transaction_date
            FROM transactions t
            JOIN products p
                ON t.product_id = p.id
            ORDER BY t.id DESC
            LIMIT 5
        """).fetchall()

    # METRIC CARDS
    st.markdown("### Business Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "📦 Total Products",
            f"{metrics['total_products']:,}"
        )

    with col2:
        st.metric(
            "🏷️ Total Stock Units",
            f"{metrics['total_units']:,}"
        )

    with col3:
        st.metric(
            "💰 Inventory Value",
            f"₹{metrics['inventory_value']:,.2f}"
        )

    with col4:
        st.metric(
            "⚠️ Low Stock Items",
            f"{low_stock['total']:,}",
            delta="Needs attention" if low_stock["total"] > 0 else "All good",
            delta_color="inverse"
        )

    st.divider()

    # LOW STOCK ALERTS
    st.markdown("### ⚠️ Low Stock Alerts")

    if low_stock_products:

        st.warning(
            f"{low_stock['total']} product(s) need stock replenishment."
        )

        st.dataframe(
            pd.DataFrame([dict(row) for row in low_stock_products]),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("All products have sufficient stock!")

    st.divider()

    # RECENT TRANSACTIONS
    st.markdown("### 🕒 Recent Transactions")

    if recent_transactions:

        transaction_df = pd.DataFrame(
            [dict(row) for row in recent_transactions]
        )

        st.dataframe(
            transaction_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No transactions recorded yet.")

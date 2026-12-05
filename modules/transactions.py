
import streamlit as st
import pandas as pd

from database import get_connection


def show_transactions():

    st.subheader("📋 Transaction History")
    st.error("TEST: UPDATED TRANSACTIONS FILE")

    # FETCH TRANSACTIONS
    with get_connection() as conn:
        transactions = conn.execute("""
            SELECT
                t.id,
                p.product_name,
                s.supplier_name,
                t.transaction_type,
                t.quantity,
                p.unit,
                t.unit_price,
                t.notes,
                t.transaction_date
            FROM transactions t
            JOIN products p
                ON t.product_id = p.id
            LEFT JOIN suppliers s
                ON t.supplier_id = s.id
            ORDER BY t.id DESC
        """).fetchall()

    if not transactions:
        st.info("No transactions recorded yet.")
        return

    df = pd.DataFrame([dict(row) for row in transactions])

    # FILTER
    transaction_filter = st.selectbox(
        "Filter Transactions",
        ["All", "Stock In", "Stock Out"]
    )

    if transaction_filter != "All":
        df = df[
            df["transaction_type"] == transaction_filter
        ]

    # DISPLAY
    if not df.empty:

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total Transactions: {len(df)}")

    else:
        st.info("No transactions found for this filter.")

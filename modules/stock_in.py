
import streamlit as st

from database import get_connection


def show_stock_in():

    st.subheader("📥 Stock In")

    with get_connection() as conn:
        products = conn.execute("""
            SELECT id, product_name, current_stock, unit,
                   purchase_price
            FROM products
            ORDER BY product_name
        """).fetchall()

        suppliers = conn.execute("""
            SELECT id, supplier_name
            FROM suppliers
            ORDER BY supplier_name
        """).fetchall()

    if not products:
        st.warning("Please add products before recording stock.")
        return

    if not suppliers:
        st.warning("Please add a supplier before recording stock.")
        return

    product_options = {
        f"{p['product_name']} (Current Stock: {p['current_stock']} {p['unit']})": p
        for p in products
    }

    supplier_options = {
        s["supplier_name"]: s["id"]
        for s in suppliers
    }

    with st.form("stock_in_form"):

        st.markdown("### Record Incoming Stock")

        selected_product = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        product = product_options[selected_product]

        selected_supplier = st.selectbox(
            "Select Supplier",
            list(supplier_options.keys())
        )

        quantity = st.number_input(
            "Quantity Received",
            min_value=1,
            value=1,
            step=1
        )

        unit_price = st.number_input(
            "Purchase Price per Unit",
            min_value=0.0,
            value=float(product["purchase_price"]),
            step=10.0
        )

        notes = st.text_area("Notes")

        submitted = st.form_submit_button(
            "Record Stock In",
            use_container_width=True
        )

        if submitted:

            with get_connection() as conn:

                conn.execute("""
                    UPDATE products
                    SET current_stock = current_stock + ?
                    WHERE id = ?
                """, (quantity, product["id"]))

                conn.execute("""
                    INSERT INTO transactions (
                        product_id,
                        supplier_id,
                        transaction_type,
                        quantity,
                        unit_price,
                        notes
                    )
                    VALUES (?, ?, 'Stock In', ?, ?, ?)
                """, (
                    product["id"],
                    supplier_options[selected_supplier],
                    quantity,
                    unit_price,
                    notes.strip()
                ))

            st.success("Stock received successfully!")
            st.rerun()

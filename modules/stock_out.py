
import streamlit as st

from database import get_connection


def show_stock_out():

    st.subheader("📤 Stock Out")

    # FETCH PRODUCTS
    with get_connection() as conn:
        products = conn.execute("""
            SELECT id, product_name, current_stock, unit,
                   selling_price
            FROM products
            ORDER BY product_name
        """).fetchall()

    if not products:
        st.warning("Please add products first.")
        return

    product_options = {
        f"{p['product_name']} (Available: {p['current_stock']} {p['unit']})": p
        for p in products
    }

    st.markdown("### Record Outgoing Stock")

    with st.form("stock_out_form"):

        selected_product = st.selectbox(
            "Select Product",
            list(product_options.keys())
        )

        product = product_options[selected_product]

        available_stock = product["current_stock"]

        st.info(
            f"Available Stock: {available_stock} {product['unit']}"
        )

        quantity = st.number_input(
            "Quantity Issued",
            min_value=1,
            max_value=max(1, available_stock),
            value=1,
            step=1,
            disabled=available_stock == 0
        )

        unit_price = st.number_input(
            "Selling Price per Unit",
            min_value=0.0,
            value=float(product["selling_price"]),
            step=10.0
        )

        notes = st.text_area("Notes")

        submitted = st.form_submit_button(
            "Record Stock Out",
            use_container_width=True
        )

        if submitted:

            if available_stock <= 0:
                st.error("This product is out of stock.")

            elif quantity > available_stock:
                st.error("Insufficient stock available.")

            else:
                with get_connection() as conn:

                    # REDUCE STOCK
                    conn.execute("""
                        UPDATE products
                        SET current_stock = current_stock - ?
                        WHERE id = ?
                    """, (quantity, product["id"]))

                    # RECORD TRANSACTION
                    conn.execute("""
                        INSERT INTO transactions (
                            product_id,
                            transaction_type,
                            quantity,
                            unit_price,
                            notes
                        )
                        VALUES (?, 'Stock Out', ?, ?, ?)
                    """, (
                        product["id"],
                        quantity,
                        unit_price,
                        notes.strip()
                    ))

                st.success("Stock issued successfully!")
                st.rerun()

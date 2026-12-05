
import streamlit as st

from database import get_connection


def show_products():

    st.subheader("📦 Product Management")
    st.error("TEST: UPDATED PRODUCTS FILE")

    # FETCH CATEGORIES
    with get_connection() as conn:
        categories = conn.execute("""
            SELECT id, category_name
            FROM categories
            ORDER BY category_name
        """).fetchall()

    category_options = {
        row["category_name"]: row["id"]
        for row in categories
    }

    # ADD PRODUCT
    st.markdown("### Add New Product")

    with st.form("add_product_form"):

        product_name = st.text_input("Product Name")
        sku = st.text_input("SKU / Product Code")

        category = st.selectbox(
            "Category",
            ["None"] + list(category_options.keys())
        )

        col1, col2 = st.columns(2)

        with col1:
            unit = st.selectbox(
                "Unit",
                ["Pieces", "Kg", "Litres", "Boxes", "Packets"]
            )

            purchase_price = st.number_input(
                "Purchase Price",
                min_value=0.0,
                value=0.0
            )

        with col2:
            selling_price = st.number_input(
                "Selling Price",
                min_value=0.0,
                value=0.0
            )

            reorder_level = st.number_input(
                "Reorder Level",
                min_value=0,
                value=5
            )

        submitted = st.form_submit_button(
            "Add Product",
            use_container_width=True
        )

        if submitted:

            if not product_name.strip():
                st.error("Product name is required.")

            else:
                try:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO products (
                                product_name, sku, category_id,
                                unit, purchase_price,
                                selling_price, reorder_level
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            product_name.strip(),
                            sku.strip() or None,
                            category_options.get(category),
                            unit,
                            purchase_price,
                            selling_price,
                            reorder_level
                        ))

                    st.success("Product added successfully!")
                    st.rerun()

                except Exception as e:
                    st.error(f"Unable to add product: {e}")

    st.divider()

    # PRODUCT LIST
    st.markdown("### Product List")

    with get_connection() as conn:
        products = conn.execute("""
            SELECT
                p.id,
                p.product_name,
                p.sku,
                c.category_name,
                p.unit,
                p.purchase_price,
                p.selling_price,
                p.current_stock,
                p.reorder_level
            FROM products p
            LEFT JOIN categories c
                ON p.category_id = c.id
            ORDER BY p.id DESC
        """).fetchall()

    if products:
        st.dataframe(
            [dict(row) for row in products],
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total Products: {len(products)}")

    else:
        st.info("No products added yet.")

    st.divider()

    # EDIT EXISTING PRODUCT
    st.markdown("### ✏️ Edit Existing Product")

    with get_connection() as conn:
        all_products = conn.execute("""
            SELECT *
            FROM products
            ORDER BY product_name
        """).fetchall()

    if all_products:

        product_options = {
            f"{p['product_name']} (SKU: {p['sku'] or 'N/A'})": dict(p)
            for p in all_products
        }

        selected_name = st.selectbox(
            "Select Product to Edit",
            list(product_options.keys()),
            key="edit_product_select"
        )

        selected_product = product_options[selected_name]

        with st.form("edit_product_form"):

            new_name = st.text_input(
                "Product Name",
                value=selected_product["product_name"]
            )

            new_sku = st.text_input(
                "SKU",
                value=selected_product["sku"] or ""
            )

            category_names = ["None"] + list(category_options.keys())

            current_category = next(
                (
                    name for name, category_id in category_options.items()
                    if category_id == selected_product["category_id"]
                ),
                "None"
            )

            new_category = st.selectbox(
                "Category",
                category_names,
                index=category_names.index(current_category)
            )

            units = ["Pieces", "Kg", "Litres", "Boxes", "Packets"]

            current_unit = selected_product["unit"]

            new_unit = st.selectbox(
                "Unit",
                units,
                index=units.index(current_unit)
                if current_unit in units else 0
            )

            col1, col2 = st.columns(2)

            with col1:
                new_purchase_price = st.number_input(
                    "Purchase Price",
                    min_value=0.0,
                    value=float(selected_product["purchase_price"])
                )

            with col2:
                new_selling_price = st.number_input(
                    "Selling Price",
                    min_value=0.0,
                    value=float(selected_product["selling_price"])
                )

            new_reorder_level = st.number_input(
                "Reorder Level",
                min_value=0,
                value=int(selected_product["reorder_level"])
            )

            update_button = st.form_submit_button(
                "Update Product",
                use_container_width=True
            )

            if update_button:

                if not new_name.strip():
                    st.error("Product name is required.")

                else:
                    try:
                        with get_connection() as conn:
                            conn.execute("""
                                UPDATE products
                                SET
                                    product_name = ?,
                                    sku = ?,
                                    category_id = ?,
                                    unit = ?,
                                    purchase_price = ?,
                                    selling_price = ?,
                                    reorder_level = ?
                                WHERE id = ?
                            """, (
                                new_name.strip(),
                                new_sku.strip() or None,
                                category_options.get(new_category),
                                new_unit,
                                new_purchase_price,
                                new_selling_price,
                                new_reorder_level,
                                selected_product["id"]
                            ))

                        st.success("Product updated successfully!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Unable to update product: {e}")

    else:
        st.info("No products available to edit.")

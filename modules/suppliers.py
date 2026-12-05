
import streamlit as st

from database import get_connection


def show_suppliers():

    st.subheader("🏢 Supplier Management")

    # ADD SUPPLIER
    st.markdown("### Add New Supplier")

    with st.form("add_supplier_form"):

        supplier_name = st.text_input("Supplier Name")
        contact_person = st.text_input("Contact Person")

        col1, col2 = st.columns(2)

        with col1:
            phone = st.text_input("Phone Number")

        with col2:
            email = st.text_input("Email Address")

        address = st.text_area("Address")

        submitted = st.form_submit_button(
            "Add Supplier",
            use_container_width=True
        )

        if submitted:

            if not supplier_name.strip():
                st.error("Supplier name is required.")

            else:

                with get_connection() as conn:
                    conn.execute("""
                        INSERT INTO suppliers (
                            supplier_name,
                            contact_person,
                            phone,
                            email,
                            address
                        )
                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        supplier_name.strip(),
                        contact_person.strip(),
                        phone.strip(),
                        email.strip(),
                        address.strip()
                    ))

                st.success("Supplier added successfully!")
                st.rerun()

    st.divider()

    # SUPPLIER LIST
    st.markdown("### Supplier List")

    with get_connection() as conn:
        suppliers = conn.execute("""
            SELECT *
            FROM suppliers
            ORDER BY id DESC
        """).fetchall()

    if not suppliers:
        st.info("No suppliers added yet.")
        return

    st.dataframe(
        [dict(row) for row in suppliers],
        use_container_width=True,
        hide_index=True
    )

    st.caption(f"Total Suppliers: {len(suppliers)}")

    st.divider()

    # EDIT SUPPLIER
    st.markdown("### ✏️ Edit Supplier")

    supplier_options = {
        f"{s['supplier_name']} (ID: {s['id']})": dict(s)
        for s in suppliers
    }

    selected_supplier_name = st.selectbox(
        "Select Supplier to Edit",
        list(supplier_options.keys()),
        key="edit_supplier"
    )

    selected_supplier = supplier_options[selected_supplier_name]

    with st.form("edit_supplier_form"):

        new_name = st.text_input(
            "Supplier Name",
            value=selected_supplier["supplier_name"]
        )

        new_contact = st.text_input(
            "Contact Person",
            value=selected_supplier["contact_person"] or ""
        )

        col1, col2 = st.columns(2)

        with col1:
            new_phone = st.text_input(
                "Phone Number",
                value=selected_supplier["phone"] or ""
            )

        with col2:
            new_email = st.text_input(
                "Email Address",
                value=selected_supplier["email"] or ""
            )

        new_address = st.text_area(
            "Address",
            value=selected_supplier["address"] or ""
        )

        update_button = st.form_submit_button(
            "Update Supplier",
            use_container_width=True
        )

        if update_button:

            if not new_name.strip():
                st.error("Supplier name is required.")

            else:
                with get_connection() as conn:
                    conn.execute("""
                        UPDATE suppliers
                        SET supplier_name = ?,
                            contact_person = ?,
                            phone = ?,
                            email = ?,
                            address = ?
                        WHERE id = ?
                    """, (
                        new_name.strip(),
                        new_contact.strip(),
                        new_phone.strip(),
                        new_email.strip(),
                        new_address.strip(),
                        selected_supplier["id"]
                    ))

                st.success("Supplier updated successfully!")
                st.rerun()

    st.divider()

    # DELETE SUPPLIER
    st.markdown("### 🗑️ Delete Supplier")

    delete_supplier_name = st.selectbox(
        "Select Supplier to Delete",
        list(supplier_options.keys()),
        key="delete_supplier"
    )

    delete_supplier = supplier_options[delete_supplier_name]

    with get_connection() as conn:
        linked_transactions = conn.execute("""
            SELECT COUNT(*)
            FROM transactions
            WHERE supplier_id = ?
        """, (delete_supplier["id"],)).fetchone()[0]

    if linked_transactions > 0:

        st.warning(
            f"This supplier is linked to {linked_transactions} transaction(s). "
            "It cannot be deleted because it is part of your transaction history."
        )

    else:

        confirm_delete = st.checkbox(
            f"I confirm that I want to delete {delete_supplier['supplier_name']}",
            key="confirm_delete_supplier"
        )

        if st.button(
            "Delete Supplier",
            disabled=not confirm_delete,
            use_container_width=True
        ):

            with get_connection() as conn:
                conn.execute("""
                    DELETE FROM suppliers
                    WHERE id = ?
                """, (delete_supplier["id"],))

            st.success("Supplier deleted successfully!")
            st.rerun()

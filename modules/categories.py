
import streamlit as st

from database import get_connection


def show_categories():

    st.subheader("🏷️ Category Management")

    # ADD CATEGORY
    st.markdown("### Add New Category")

    with st.form("add_category_form"):

        category_name = st.text_input("Category Name")

        description = st.text_area("Description")

        submitted = st.form_submit_button(
            "Add Category",
            use_container_width=True
        )

        if submitted:

            if not category_name.strip():
                st.error("Category name is required.")

            else:
                try:
                    with get_connection() as conn:
                        conn.execute("""
                            INSERT INTO categories (
                                category_name,
                                description
                            )
                            VALUES (?, ?)
                        """, (
                            category_name.strip(),
                            description.strip()
                        ))

                    st.success("Category added successfully!")
                    st.rerun()

                except Exception:
                    st.error("This category already exists.")

    st.divider()

    # CATEGORY LIST
    st.markdown("### Existing Categories")

    with get_connection() as conn:
        categories = conn.execute("""
            SELECT id, category_name, description
            FROM categories
            ORDER BY category_name
        """).fetchall()

    if categories:

        st.dataframe(
            [dict(row) for row in categories],
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Total Categories: {len(categories)}")

    else:
        st.info("No categories added yet.")

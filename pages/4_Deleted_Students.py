
import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Deleted Students",
    page_icon="🗑️",
    layout="wide"
)
# Login Protection

if not st.session_state.get("logged_in", False):
    st.error("Please login first.")
    st.stop()
st.title("🗑️ Deleted Students Backup")
st.write("View and restore deleted student records.")

def load_deleted():
    with sqlite3.connect("students.db") as conn:
        return pd.read_sql_query(
            "SELECT * FROM deleted_students ORDER BY Deleted_At DESC",
            conn
        )

data = load_deleted()

if data.empty:
    st.info("No deleted student records found.")

else:
    st.subheader("📋 Deleted Student Records")
    st.dataframe(data, use_container_width=True)

    st.write(f"Total deleted students: {len(data)}")

    st.divider()

    st.subheader("♻️ Restore Student")

    selected_id = st.selectbox(
        "Select Student ID to restore",
        data["Student_ID"].tolist()
    )

    if st.button("Restore Student"):
        try:
            with sqlite3.connect("students.db") as conn:
                conn.execute("""
                    INSERT INTO students
                    (Student_ID, Name, Gender, Maths, Science,
                     English, Computer, Attendance)
                    SELECT Student_ID, Name, Gender, Maths,
                           Science, English, Computer, Attendance
                    FROM deleted_students
                    WHERE Student_ID = ?
                """, (selected_id,))

                conn.execute(
                    "DELETE FROM deleted_students WHERE Student_ID = ?",
                    (selected_id,)
                )

            st.success("Student restored successfully!")
            st.rerun()

        except sqlite3.IntegrityError:
            st.error("This Student ID already exists in active records.")

    st.divider()

    st.subheader("⚠️ Permanently Delete")

    confirm = st.checkbox(
        f"Permanently delete Student ID {selected_id}"
    )

    if st.button("Delete Permanently"):
        if confirm:
            with sqlite3.connect("students.db") as conn:
                conn.execute(
                    "DELETE FROM deleted_students WHERE Student_ID = ?",
                    (selected_id,)
                )

            st.success("Student permanently deleted!")
            st.rerun()
        else:
            st.warning("Please confirm deletion.")

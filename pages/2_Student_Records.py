
import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Student Records",
    page_icon="📋",
    layout="wide"
)
# Login Protection

if not st.session_state.get("logged_in", False):
    st.error("Please login first.")
    st.stop()
DB_NAME = "students.db"

def load_data():
    with sqlite3.connect(DB_NAME) as conn:
        return pd.read_sql_query(
            "SELECT * FROM students ORDER BY Student_ID",
            conn
        )

st.title("📋 Student Records Management")

data = load_data()

if data.empty:
    st.warning("No student records available.")
    st.stop()

# Search
st.subheader("🔍 Search Student")
search = st.text_input("Enter Student ID or Name")

if search:
    filtered = data[
        data["Name"].str.contains(search, case=False, na=False)
        | data["Student_ID"].astype(str).str.contains(search)
    ]
else:
    filtered = data

st.dataframe(filtered, use_container_width=True)

# Edit
st.subheader("✏️ Edit Student")

selected_id = st.selectbox(
    "Select Student ID",
    data["Student_ID"].tolist()
)

student = data[data["Student_ID"] == selected_id].iloc[0]

with st.form("edit_form"):
    name = st.text_input("Name", value=student["Name"])

    gender = st.selectbox(
        "Gender",
        ["Male", "Female", "Other"],
        index=["Male", "Female", "Other"].index(student["Gender"])
    )

    maths = st.number_input("Maths", 0, 100, int(student["Maths"]))
    science = st.number_input("Science", 0, 100, int(student["Science"]))
    english = st.number_input("English", 0, 100, int(student["English"]))
    computer = st.number_input("Computer", 0, 100, int(student["Computer"]))
    attendance = st.number_input(
        "Attendance", 0.0, 100.0, float(student["Attendance"])
    )

    update = st.form_submit_button("Update Student")

    if update:
        if not name.strip():
            st.error("Enter student name.")
        else:
            with sqlite3.connect(DB_NAME) as conn:
                conn.execute("""
                    UPDATE students
                    SET Name=?, Gender=?, Maths=?, Science=?,
                        English=?, Computer=?, Attendance=?
                    WHERE Student_ID=?
                """, (
                    name.strip(), gender, maths, science,
                    english, computer, attendance, selected_id
                ))

            st.success("Student updated successfully!")
            st.rerun()

# Delete with backup
st.subheader("🗑️ Delete Student")

confirm = st.checkbox(
    f"Move Student ID {selected_id} to Deleted Students Backup"
)

if st.button("Delete Student"):
    if confirm:
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute("""
                INSERT INTO deleted_students
                (Student_ID, Name, Gender, Maths, Science,
                 English, Computer, Attendance, Deleted_At)
                SELECT Student_ID, Name, Gender, Maths,
                       Science, English, Computer, Attendance,
                       datetime('now', 'localtime')
                FROM students
                WHERE Student_ID=?
            """, (selected_id,))

            conn.execute(
                "DELETE FROM students WHERE Student_ID=?",
                (selected_id,)
            )

        st.success("Student moved to backup successfully!")
        st.rerun()
    else:
        st.warning("Please confirm before deleting.")

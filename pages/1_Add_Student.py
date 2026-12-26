
import streamlit as st
import sqlite3

st.set_page_config(
    page_title="Add Student",
    page_icon="🎓",
    layout="centered"
)
# Login Protection

if not st.session_state.get("logged_in", False):
    st.error("Please login first.")
    st.stop()
st.title("🎓 Add New Student")
st.write("Enter student details below.")

with st.form("student_form"):

    student_id = st.number_input(
        "Student ID",
        min_value=1,
        step=1
    )

    name = st.text_input("Student Name")

    gender = st.selectbox(
        "Gender",
        ["Male", "Female", "Other"]
    )

    st.subheader("Subject Marks")

    col1, col2 = st.columns(2)

    with col1:
        maths = st.number_input("Maths", 0, 100, 0)
        science = st.number_input("Science", 0, 100, 0)

    with col2:
        english = st.number_input("English", 0, 100, 0)
        computer = st.number_input("Computer", 0, 100, 0)

    attendance = st.number_input(
        "Attendance (%)",
        min_value=0.0,
        max_value=100.0,
        value=0.0
    )

    submitted = st.form_submit_button(
        "➕ Add Student",
        use_container_width=True
    )

    if submitted:

        if not name.strip():
            st.error("Please enter student name.")

        else:
            try:
                with sqlite3.connect("students.db") as conn:
                    conn.execute("""
                        INSERT INTO students
                        (Student_ID, Name, Gender, Maths,
                         Science, English, Computer, Attendance)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        int(student_id),
                        name.strip(),
                        gender,
                        maths,
                        science,
                        english,
                        computer,
                        attendance
                    ))

                st.success(
                    f"Student {name} added successfully!"
                )

            except sqlite3.IntegrityError:
                st.error("This Student ID already exists!")

            except sqlite3.Error as e:
                st.error(f"Database error: {e}")

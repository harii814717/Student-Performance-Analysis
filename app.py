
import streamlit as st
import pandas as pd
import sqlite3
import io

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)

import hashlib

# Initialize database tables for local and cloud
def initialize_database():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            Student_ID INTEGER PRIMARY KEY,
            Name TEXT NOT NULL,
            Gender TEXT,
            Maths INTEGER,
            Science INTEGER,
            English INTEGER,
            Computer INTEGER,
            Attendance REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS deleted_students (
            Student_ID INTEGER,
            Name TEXT,
            Gender TEXT,
            Maths INTEGER,
            Science INTEGER,
            English INTEGER,
            Computer INTEGER,
            Attendance REAL,
            Deleted_At TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            User_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            Full_Name TEXT NOT NULL,
            Username TEXT UNIQUE NOT NULL,
            Email TEXT UNIQUE NOT NULL,
            PIN_Hash TEXT NOT NULL,
            Salt TEXT NOT NULL,
            Role TEXT NOT NULL DEFAULT 'user',
            Status TEXT NOT NULL DEFAULT 'Active',
            Created_At TEXT DEFAULT
            (datetime('now','localtime'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS login_history (
            Login_ID INTEGER PRIMARY KEY AUTOINCREMENT,
            User_ID INTEGER,
            Username TEXT NOT NULL,
            Login_Time TEXT DEFAULT
            (datetime('now','localtime')),
            Logout_Time TEXT,
            Status TEXT NOT NULL,
            FOREIGN KEY (User_ID) REFERENCES users(User_ID)
        )
    """)

    conn.commit()
    conn.close()


initialize_database()

# Verify PIN
def verify_pin(pin, salt, stored_hash):
    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode(),
        salt.encode(),
        310000
    ).hex()

    return entered_hash == stored_hash


# Create initial cloud admin account
import secrets

def create_cloud_admin():
    conn = sqlite3.connect("students.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT User_ID FROM users WHERE Role='admin'"
    )

    if cursor.fetchone() is None:
        try:
            name = st.secrets["ADMIN_NAME"]
            username = st.secrets["ADMIN_USERNAME"]
            email = st.secrets["ADMIN_EMAIL"]
            pin = st.secrets["ADMIN_PIN"]

            if not pin.isdigit() or len(pin) != 6:
                st.error("Admin PIN must be 6 digits.")
                conn.close()
                return

            salt = secrets.token_hex(16)

            pin_hash = hashlib.pbkdf2_hmac(
                "sha256",
                pin.encode(),
                salt.encode(),
                310000
            ).hex()

            cursor.execute("""
                INSERT INTO users
                (Full_Name, Username, Email,
                 PIN_Hash, Salt, Role)
                VALUES (?, ?, ?, ?, ?, 'admin')
            """, (name, username, email, pin_hash, salt))

            conn.commit()

        except KeyError:
            st.error("Admin secrets are not configured.")

    conn.close()


create_cloud_admin()

# LOGIN SYSTEM
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:

    st.title("🔐 Student Dashboard Login")
    st.write("Login with your registered account.")

    with st.form("login_form"):

        username = st.text_input("Username")
        pin = st.text_input(
            "Security PIN",
            type="password"
        )

        login_button = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if login_button:

        conn = sqlite3.connect("students.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT User_ID, Full_Name, Username,
                   PIN_Hash, Salt, Role, Status
            FROM users
            WHERE Username = ?
        """, (username.strip(),))

        user = cursor.fetchone()

        if user:

            user_id, full_name, user_name, pin_hash, salt, role, status = user

            if status != "Active":
                st.error("Your account is inactive.")

            elif verify_pin(pin, salt, pin_hash):

                cursor.execute("""
                    INSERT INTO login_history
                    (User_ID, Username, Status)
                    VALUES (?, ?, 'Success')
                """, (user_id, user_name))

                login_id = cursor.lastrowid
                conn.commit()

                st.session_state["logged_in"] = True
                st.session_state["user_id"] = user_id
                st.session_state["username"] = user_name
                st.session_state["full_name"] = full_name
                st.session_state["role"] = role
                st.session_state["login_id"] = login_id

                conn.close()
                st.rerun()

            else:
                cursor.execute("""
                    INSERT INTO login_history
                    (User_ID, Username, Status)
                    VALUES (?, ?, 'Failed')
                """, (user_id, user_name))

                conn.commit()
                st.error("Incorrect PIN.")

        else:
            cursor.execute("""
                INSERT INTO login_history
                (Username, Status)
                VALUES (?, 'Failed')
            """, (username.strip(),))

            conn.commit()
            st.error("Username not found.")

        conn.close()

    st.stop()


# LOGOUT BUTTON
with st.sidebar:
    st.write(f"Welcome, {st.session_state['full_name']}")

    if st.button("🚪 Logout"):

        conn = sqlite3.connect("students.db")

        conn.execute("""
            UPDATE login_history
            SET Logout_Time = datetime('now','localtime')
            WHERE Login_ID = ?
        """, (st.session_state["login_id"],))

        conn.commit()
        conn.close()

        st.session_state["logged_in"] = False
        st.rerun()

# Load data from SQLite database
def load_data():
    conn = sqlite3.connect("students.db")
    data = pd.read_sql_query(
        "SELECT * FROM students ORDER BY Student_ID",
        conn
    )
    conn.close()
    return data


st.title("🎓 Student Performance Analysis")
st.write("Interactive Student Data Analytics Dashboard")

st.divider()

# Read latest database records
data = load_data()

if data.empty:
    st.warning("No student records available. Please add students.")
    st.stop()

# Calculate performance
subjects = ["Maths", "Science", "English", "Computer"]

data["Total"] = data[subjects].sum(axis=1)
data["Average"] = data[subjects].mean(axis=1)
data["Result"] = data[subjects].ge(35).all(axis=1).map({
    True: "PASS",
    False: "FAIL"
})

# Interactive Dashboard Filters

st.subheader("🔍 Filter Student Data")

col1, col2 = st.columns(2)

with col1:
    selected_gender = st.selectbox(
        "Select Gender",
        ["All"] + sorted(data["Gender"].dropna().unique().tolist())
    )

with col2:
    selected_subject = st.selectbox(
        "Select Subject",
        ["All", "Maths", "Science", "English", "Computer"]
    )

filtered_data = data.copy()

if selected_gender != "All":
    filtered_data = filtered_data[
        filtered_data["Gender"] == selected_gender
    ]

st.write("Filtered Student Count:", len(filtered_data))

# Dashboard metrics
total_students = len(data)
average_marks = data["Average"].mean()
pass_count = (data["Result"] == "PASS").sum()
pass_percentage = (pass_count / total_students) * 100

topper = data.loc[data["Average"].idxmax()]

st.subheader("📊 Dashboard Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Students", total_students)
col2.metric("Average Marks", f"{average_marks:.2f}")
col3.metric("Pass Percentage", f"{pass_percentage:.1f}%")
col4.metric("Topper", topper["Name"])

st.divider()

# Subject analysis
st.subheader("📚 Subject-wise Performance")

subject_average = data[subjects].mean()

st.bar_chart(subject_average)

st.divider()

# Pass and fail analysis
st.subheader("📈 Pass / Fail Analysis")

result_counts = data["Result"].value_counts()

st.bar_chart(result_counts)

st.divider()

# Student records
st.subheader("👨‍🎓 Student Records")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)

# Download CSV
csv_data = data.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Student Report",
    data=csv_data,
    file_name="student_performance_report.csv",
    mime="text/csv"
)



# Excel Report Download
st.subheader("📥 Download Excel Report")

excel_buffer = io.BytesIO()

with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:

    data.to_excel(
        writer,
        sheet_name="Student Records",
        index=False
    )

    subject_summary = data[subjects].mean().reset_index()
    subject_summary.columns = ["Subject", "Average Marks"]

    subject_summary.to_excel(
        writer,
        sheet_name="Subject Analysis",
        index=False
    )

st.download_button(
    label="📊 Download Excel Report",
    data=excel_buffer.getvalue(),
    file_name="Student_Performance_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

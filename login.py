
import streamlit as st
import sqlite3
import hashlib

st.set_page_config(
    page_title="Secure Login",
    page_icon="🔐",
    layout="centered"
)

DB_NAME = "students.db"


def verify_pin(pin, salt, stored_hash):
    entered_hash = hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode(),
        salt.encode(),
        310000
    ).hex()

    return entered_hash == stored_hash


st.title("🔐 Student Dashboard Login")
st.write("Login using your registered account.")

with st.form("login_form"):
    username = st.text_input("Username")
    pin = st.text_input("Security PIN", type="password")

    login_button = st.form_submit_button(
        "Login",
        use_container_width=True
    )

if login_button:

    conn = sqlite3.connect(DB_NAME)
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

            conn.commit()

            st.session_state["logged_in"] = True
            st.session_state["user_id"] = user_id
            st.session_state["username"] = user_name
            st.session_state["full_name"] = full_name
            st.session_state["role"] = role
            st.session_state["login_id"] = cursor.lastrowid

            st.success(f"Welcome, {full_name}!")
            st.switch_page("app.py")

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
        st.error("User not found.")

    conn.close()

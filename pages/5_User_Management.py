
import streamlit as st
import sqlite3
import hashlib
import secrets
import re

st.set_page_config(
    page_title="User Management",
    page_icon="👥",
    layout="wide"
)

# Admin protection
if not st.session_state.get("logged_in"):
    st.error("Please login first.")
    st.stop()

if st.session_state.get("role") != "admin":
    st.error("Admin access only.")
    st.stop()


def hash_pin(pin, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode(),
        salt.encode(),
        310000
    ).hex()


st.title("👥 Admin - User Management")

st.subheader("➕ Create New User")

with st.form("create_user_form"):

    full_name = st.text_input("Full Name")
    username = st.text_input("Username")
    email = st.text_input("Email")

    pin = st.text_input(
        "Create 6-digit PIN",
        type="password"
    )

    confirm_pin = st.text_input(
        "Confirm PIN",
        type="password"
    )

    create_button = st.form_submit_button(
        "Create User",
        use_container_width=True
    )


if create_button:

    if not all([
        full_name.strip(),
        username.strip(),
        email.strip(),
        pin,
        confirm_pin
    ]):
        st.error("Please fill all fields.")

    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()):
        st.error("Enter a valid email address.")

    elif not pin.isdigit() or len(pin) != 6:
        st.error("PIN must contain exactly 6 digits.")

    elif pin != confirm_pin:
        st.error("PINs do not match.")

    else:
        salt = secrets.token_hex(16)
        pin_hash = hash_pin(pin, salt)

        conn = sqlite3.connect("students.db")

        try:
            conn.execute("""
                INSERT INTO users
                (Full_Name, Username, Email,
                 PIN_Hash, Salt, Role, Status)
                VALUES (?, ?, ?, ?, ?, 'user', 'Active')
            """, (
                full_name.strip(),
                username.strip(),
                email.strip(),
                pin_hash,
                salt
            ))

            conn.commit()
            st.success("User created successfully!")

        except sqlite3.IntegrityError:
            st.error("Username or Email already exists.")

        finally:
            conn.close()


st.divider()

st.subheader("📋 Registered Users")

conn = sqlite3.connect("students.db")

users = conn.execute("""
    SELECT User_ID, Full_Name, Username,
           Email, Role, Status, Created_At
    FROM users
    ORDER BY User_ID
""").fetchall()

conn.close()

if users:
    st.dataframe(
        users,
        use_container_width=True,
        hide_index=True,
        column_config={
            "0": "User ID",
            "1": "Full Name",
            "2": "Username",
            "3": "Email",
            "4": "Role",
            "5": "Status",
            "6": "Created At"
        }
    )
else:
    st.info("No users found.")

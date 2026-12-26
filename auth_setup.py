
import sqlite3
import hashlib
import secrets
from getpass import getpass

DB_NAME = "students.db"


def hash_pin(pin, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        pin.encode(),
        salt.encode(),
        310000
    ).hex()


conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# Users table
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
    Created_At TEXT DEFAULT (datetime('now','localtime'))
)
""")

# Login history table
cursor.execute("""
CREATE TABLE IF NOT EXISTS login_history (
    Login_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    User_ID INTEGER,
    Username TEXT NOT NULL,
    Login_Time TEXT DEFAULT (datetime('now','localtime')),
    Logout_Time TEXT,
    Status TEXT NOT NULL,
    FOREIGN KEY (User_ID) REFERENCES users(User_ID)
)
""")

conn.commit()

# Create first admin only if no admin exists
cursor.execute(
    "SELECT User_ID FROM users WHERE Role='admin'"
)

if cursor.fetchone() is None:

    print("\n--- CREATE ADMIN ACCOUNT ---")

    name = input("Admin Full Name: ").strip()
    username = input("Admin Username: ").strip()
    email = input("Admin Email: ").strip()

    pin = getpass("Create 6-digit PIN: ")
    confirm_pin = getpass("Confirm PIN: ")

    if not name or not username or not email:
        print("All details are required.")

    elif not pin.isdigit() or len(pin) != 6:
        print("PIN must contain exactly 6 digits.")

    elif pin != confirm_pin:
        print("PINs do not match.")

    else:
        salt = secrets.token_hex(16)
        pin_hash = hash_pin(pin, salt)

        cursor.execute("""
        INSERT INTO users
        (Full_Name, Username, Email, PIN_Hash, Salt, Role)
        VALUES (?, ?, ?, ?, ?, 'admin')
        """, (name, username, email, pin_hash, salt))

        conn.commit()
        print("\nAdmin account created successfully!")

else:
    print("Admin account already exists.")

conn.close()


import sqlite3
import csv
import os

DB_NAME = "students.db"
CSV_FILE = "students.csv"


def create_database():
    conn = sqlite3.connect(DB_NAME)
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

    conn.commit()
    conn.close()

    print("Database created successfully!")


def import_csv_data():
    if not os.path.exists(CSV_FILE):
        print("CSV file not found!")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for row in reader:
            cursor.execute("""
                INSERT OR IGNORE INTO students
                (Student_ID, Name, Gender, Maths, Science,
                 English, Computer, Attendance)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                int(row["Student_ID"]),
                row["Name"],
                row["Gender"],
                int(row["Maths"]),
                int(row["Science"]),
                int(row["English"]),
                int(row["Computer"]),
                float(row["Attendance"])
            ))

    conn.commit()
    conn.close()

    print("CSV data imported successfully!")


def create_deleted_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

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

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_database()
    import_csv_data()
    create_deleted_table()

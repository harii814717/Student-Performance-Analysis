import sqlite3

conn = sqlite3.connect("students.db")
cursor = conn.cursor()

# Clear existing student records
cursor.execute("DELETE FROM students")

# Clear deleted student backup records
cursor.execute("DELETE FROM deleted_students")

conn.commit()
conn.close()

print("All old student records cleared successfully!")
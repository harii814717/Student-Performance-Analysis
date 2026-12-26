
import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Advanced Analytics",
    page_icon="📊",
    layout="wide"
)
# Login Protection

if not st.session_state.get("logged_in", False):
    st.error("Please login first.")
    st.stop()
st.title("📊 Advanced Student Analytics")

# Load database
with sqlite3.connect("students.db") as conn:
    data = pd.read_sql_query(
        "SELECT * FROM students",
        conn
    )

if data.empty:
    st.warning("No student data available.")
    st.stop()

subjects = ["Maths", "Science", "English", "Computer"]

data["Average"] = data[subjects].mean(axis=1)
data["Total"] = data[subjects].sum(axis=1)

data["Result"] = data[subjects].ge(35).all(axis=1).map({
    True: "PASS",
    False: "FAIL"
})

# Filters
st.subheader("🔍 Student Filters")

gender_filter = st.selectbox(
    "Select Gender",
    ["All"] + sorted(data["Gender"].dropna().unique().tolist())
)

if gender_filter != "All":
    filtered_data = data[data["Gender"] == gender_filter]
else:
    filtered_data = data.copy()

if filtered_data.empty:
    st.warning("No students found.")
    st.stop()

st.write(f"Students selected: {len(filtered_data)}")

st.divider()

# Subject analysis
st.subheader("📚 Subject-wise Average Marks")

subject_avg = filtered_data[subjects].mean()

st.bar_chart(subject_avg)

# Gender analysis
st.subheader("👥 Gender-wise Student Count")

gender_count = filtered_data["Gender"].value_counts()

st.bar_chart(gender_count)

# Attendance analysis
st.subheader("📈 Attendance vs Average Marks")

st.scatter_chart(
    filtered_data,
    x="Attendance",
    y="Average",
    color="Gender"
)

# Pass fail analysis
st.subheader("📋 Pass / Fail Analysis")

result_count = filtered_data["Result"].value_counts()

st.bar_chart(result_count)

# Top performers
st.subheader("🏆 Top 5 Students")

top_students = filtered_data.nlargest(
    5, "Average"
)[["Student_ID", "Name", "Average", "Attendance"]]

st.dataframe(
    top_students,
    use_container_width=True,
    hide_index=True
)
st.divider()

# Gender-wise Student Records
st.divider()

st.subheader("👥 Gender-wise Student Records")

if gender_filter == "All":
    st.info("Showing all students")
else:
    st.info(f"Showing {gender_filter} students only")

st.dataframe(
    filtered_data[
        [
            "Student_ID",
            "Name",
            "Gender",
            "Maths",
            "Science",
            "English",
            "Computer",
            "Average",
            "Attendance",
            "Result"
        ]
    ],
    use_container_width=True,
    hide_index=True
)
# Download Filtered Student Report
st.divider()
st.subheader("📥 Download Student Report")

import io

excel_buffer = io.BytesIO()

with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
    filtered_data.to_excel(
        writer,
        sheet_name="Student Records",
        index=False
    )

st.download_button(
    label="📊 Download Excel Report",
    data=excel_buffer.getvalue(),
    file_name="Student_Analytics_Report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

st.success("Advanced Analytics Loaded Successfully!")
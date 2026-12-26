
import streamlit as st
import pandas as pd
import sqlite3

st.set_page_config(
    page_title="Login History",
    page_icon="📜",
    layout="wide"
)

# Admin protection
if not st.session_state.get("logged_in"):
    st.error("Please login first.")
    st.stop()

if st.session_state.get("role") != "admin":
    st.error("Admin access only.")
    st.stop()

st.title("📜 User Login History")

conn = sqlite3.connect("students.db")

history = pd.read_sql_query("""
    SELECT
        Login_ID,
        User_ID,
        Username,
        Login_Time,
        Logout_Time,
        Status
    FROM login_history
    ORDER BY Login_ID DESC
""", conn)

conn.close()

# Summary
total_logins = len(history)
successful = len(history[history["Status"] == "Success"])
failed = len(history[history["Status"] == "Failed"])

col1, col2, col3 = st.columns(3)

col1.metric("Total Attempts", total_logins)
col2.metric("Successful Logins", successful)
col3.metric("Failed Attempts", failed)

st.divider()

# Login history table
st.subheader("📋 Complete Login Records")

if not history.empty:

    st.dataframe(
        history,
        use_container_width=True,
        hide_index=True
    )

    csv_data = history.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download Login History",
        data=csv_data,
        file_name="login_history.csv",
        mime="text/csv"
    )

else:
    st.info("No login history available yet.")

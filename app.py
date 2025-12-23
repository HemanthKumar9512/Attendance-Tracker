import streamlit as st
import pandas as pd
import sqlite3
import datetime

st.set_page_config(page_title="Attendance System", layout="wide")
st.title("📊 Global Attendance System")

# Login
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    username = st.text_input("Username", value="admin")
    password = st.text_input("Password", type="password", value="admin123")
    
    if st.button("Login"):
        if username == "admin" and password == "admin123":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Wrong credentials!")
else:
    # Dashboard
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Students", "150")
    with col2:
        st.metric("Present Today", "120")
    with col3:
        st.metric("Absent Today", "20")
    with col4:
        st.metric("Attendance Rate", "86%")
    
    # Add student
    with st.expander("Add New Student"):
        student_id = st.text_input("Student ID")
        name = st.text_input("Name")
        if st.button("Add Student"):
            st.success(f"Added {name}")
    
    # Mark attendance
    with st.expander("Mark Attendance"):
        st_id = st.text_input("Student ID to mark")
        status = st.selectbox("Status", ["Present", "Absent", "Late"])
        if st.button("Mark"):
            st.success(f"Marked {st_id} as {status}")
    
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()
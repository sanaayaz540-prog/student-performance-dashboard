
import streamlit as st
import pandas as pd
import pyodbc
import bcrypt

st.set_page_config(page_title="Student Performance Dashboard")

# Database connection
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=studentperformance;"
    "Trusted_Connection=yes;"
)

# Login session
if "login" not in st.session_state:
    st.session_state.login = False

if "username" not in st.session_state:
    st.session_state.username = ""

# Login and Signup
if st.session_state.login == False:

    st.title("Student Performance Dashboard")

    choice = st.selectbox("Select Option", ["Login", "Signup"])

    # Login
    if choice == "Login":

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            if username == "" or password == "":
                st.warning("Please enter username and password.")

            else:
                conn = pyodbc.connect(conn_str)
                cur = conn.cursor()

                cur.execute(
                    "SELECT password_hash FROM dbo.Users WHERE username = ?",
                    (username,)
                )

                result = cur.fetchone()
                conn.close()

                if result and bcrypt.checkpw(
                    password.encode(),
                    result[0].encode()
                ):
                    st.session_state.login = True
                    st.session_state.username = username
                    st.rerun()

                else:
                    st.error("Invalid username or password.")

    # Signup
    else:

        username = st.text_input("New Username")
        password = st.text_input("New Password", type="password")

        if st.button("Create Account"):

            if len(username) < 3 or len(password) < 8:
                st.warning("Username must have 3 and password 8 characters.")

            else:
                conn = pyodbc.connect(conn_str)
                cur = conn.cursor()

                cur.execute(
                    "SELECT username FROM dbo.Users WHERE username = ?",
                    (username,)
                )

                result = cur.fetchone()

                if result:
                    st.error("Username already exists.")

                else:
                    hashed_password = bcrypt.hashpw(
                        password.encode(),
                        bcrypt.gensalt()
                    ).decode()

                    cur.execute(
                        "INSERT INTO dbo.Users (username, password_hash) VALUES (?, ?)",
                        (username, hashed_password)
                    )

                    conn.commit()
                    st.success("Account created successfully!")

                conn.close()

# Dashboard
else:

    st.title("Student Performance Dashboard")

    st.write("Welcome,", st.session_state.username)

    if st.button("Logout"):
        st.session_state.login = False
        st.session_state.username = ""
        st.rerun()

    # Read dataset
    df = pd.read_csv("StudentPerformanceFactors.csv")

    st.subheader("Dataset Preview")

    st.write("Total Rows:", len(df))
    st.write("Total Columns:", len(df.columns))

    st.dataframe(df.head(15))

    # Chart
    st.subheader("Visualization")

    columns = df.select_dtypes(include="number").columns.tolist()

    if columns:
        selected_column = st.selectbox("Select a column", columns)
        st.bar_chart(df[selected_column].head(25))

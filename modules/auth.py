import bcrypt
import mysql.connector
import streamlit as st

from database import get_connection


def hash_password(plain_password):
    """Turn a plain password into a bcrypt hash (safe to store in the database)."""
    return bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password, stored_hash):
    """Check a typed password against the stored hash."""
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), stored_hash.encode("utf-8"))
    except ValueError:
        return False


def create_user(username, password, role="Admin"):
    """Create a user with a hashed password. Returns the new user_id."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (%s, %s, %s)",
            (username, hash_password(password), role),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()


def get_user(username):
    """Return the user row as a dictionary, or None if not found."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def authenticate(username, password):
    """Return the user if the username and password are correct, otherwise None."""
    user = get_user(username)
    if user and verify_password(password, user["password_hash"]):
        return user
    return None


def login_screen():
    """Show the login form. On success, store the user in the session."""
    st.title("🔐 Employee Management System")
    st.subheader("Please log in")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")
    if submitted:
        user = authenticate(username.strip(), password)
        if user:
            st.session_state["user"] = {"username": user["username"], "role": user["role"]}
            st.rerun()
        else:
            st.error("Invalid username or password.")


def logout():
    """Clear the session and return to the login screen."""
    st.session_state.clear()
    st.rerun()
from getpass import getpass

import mysql.connector

from modules.auth import create_user

username = input("Username: ").strip()
password = getpass("Password (typing is hidden): ")
role = input("Role (Admin or Viewer) [Admin]: ").strip() or "Admin"

if not username or len(password) < 6:
    print("Username is required and the password must be at least 6 characters.")
elif len(password.encode("utf-8")) > 72:
    print("Password is too long (bcrypt allows at most 72 bytes).")
elif role not in ("Admin", "Viewer"):
    print("Role must be Admin or Viewer.")
else:
    try:
        user_id = create_user(username, password, role)
        print(f"User '{username}' created with ID {user_id} and role {role}.")
    except mysql.connector.IntegrityError:
        print("That username already exists.")
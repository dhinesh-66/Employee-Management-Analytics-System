import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Create and return a new connection to the MySQL database."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


if __name__ == "__main__":
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM employees")
    print("Connected! Employees in database:", cursor.fetchone()[0])
    cursor.close()
    conn.close()
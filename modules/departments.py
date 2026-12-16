from database import get_connection


def get_all_departments():
    """READ: return all departments with their employee counts."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT d.dept_id, d.dept_name, d.location,
               COUNT(e.emp_id) AS employee_count
        FROM departments d
        LEFT JOIN employees e ON d.dept_id = e.dept_id
        GROUP BY d.dept_id, d.dept_name, d.location
        ORDER BY d.dept_id
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def add_department(dept_name, location):
    """CREATE: insert a new department and return its ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO departments (dept_name, location) VALUES (%s, %s)",
        (dept_name, location),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_department(dept_id, dept_name, location):
    """UPDATE: change a department's name or location."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE departments SET dept_name=%s, location=%s WHERE dept_id=%s",
        (dept_name, location, dept_id),
    )
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed


def delete_department(dept_id):
    """DELETE: remove a department only if it has no employees."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM employees WHERE dept_id=%s", (dept_id,))
    if cursor.fetchone()[0] > 0:
        cursor.close()
        conn.close()
        return -1  # blocked: department still has employees
    cursor.execute("DELETE FROM departments WHERE dept_id=%s", (dept_id,))
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed
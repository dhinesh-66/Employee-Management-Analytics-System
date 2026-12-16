from database import get_connection


def get_all_employees():
    """READ: return all employees with their department names."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT e.emp_id, e.name, e.email, e.gender, e.hire_date,
               e.job_role, e.salary, d.dept_name, e.status
        FROM employees e
        LEFT JOIN departments d ON e.dept_id = d.dept_id
        ORDER BY e.emp_id
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def add_employee(name, email, gender, hire_date, job_role, salary, dept_id):
    """CREATE: insert a new employee and return the new emp_id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO employees
        (name, email, gender, hire_date, job_role, salary, dept_id)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (name, email, gender, hire_date, job_role, salary, dept_id),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id


def update_employee(emp_id, name, email, gender, hire_date, job_role, salary, dept_id, status):
    """UPDATE: change an existing employee's details."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE employees
        SET name=%s, email=%s, gender=%s, hire_date=%s,
            job_role=%s, salary=%s, dept_id=%s, status=%s
        WHERE emp_id=%s
        """,
        (name, email, gender, hire_date, job_role, salary, dept_id, status, emp_id),
    )
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed


def delete_employee(emp_id):
    """DELETE: remove an employee by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE emp_id=%s", (emp_id,))
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed
from database import get_connection


def mark_attendance(emp_id, attendance_date, status, check_in=None, check_out=None):
    """CREATE/UPDATE: mark attendance. If a record already exists for that
    employee and date, it is updated instead of duplicated."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO attendance (emp_id, attendance_date, status, check_in, check_out)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            status = VALUES(status),
            check_in = VALUES(check_in),
            check_out = VALUES(check_out)
        """,
        (emp_id, attendance_date, status, check_in, check_out),
    )
    conn.commit()
    cursor.close()
    conn.close()


def get_attendance_by_date(attendance_date):
    """READ: everyone's attendance for one date."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT a.attendance_id, e.emp_id, e.name, a.status, a.check_in, a.check_out
        FROM attendance a
        INNER JOIN employees e ON a.emp_id = e.emp_id
        WHERE a.attendance_date = %s
        ORDER BY e.emp_id
        """,
        (attendance_date,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_employee_attendance(emp_id):
    """READ: the full attendance history of one employee."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT attendance_date, status, check_in, check_out
        FROM attendance
        WHERE emp_id = %s
        ORDER BY attendance_date DESC
        """,
        (emp_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_monthly_summary(year, month):
    """READ: Present/Absent/Leave counts per employee for one month."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT e.emp_id, e.name,
               SUM(a.status = 'Present') AS present_days,
               SUM(a.status = 'Absent')  AS absent_days,
               SUM(a.status = 'Leave')   AS leave_days
        FROM employees e
        LEFT JOIN attendance a
               ON e.emp_id = a.emp_id
              AND YEAR(a.attendance_date) = %s
              AND MONTH(a.attendance_date) = %s
        GROUP BY e.emp_id, e.name
        ORDER BY e.emp_id
        """,
        (year, month),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def delete_attendance(emp_id, attendance_date):
    """DELETE: remove one attendance record."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM attendance WHERE emp_id = %s AND attendance_date = %s",
        (emp_id, attendance_date),
    )
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed
from database import get_connection


def add_salary_record(emp_id, pay_month, basic_pay, bonus=0, deductions=0, payment_status="Pending"):
    """CREATE/UPDATE: add a salary record for one employee and month.
    If one already exists for that month, it is updated instead."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO salary (emp_id, pay_month, basic_pay, bonus, deductions, payment_status)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            basic_pay = VALUES(basic_pay),
            bonus = VALUES(bonus),
            deductions = VALUES(deductions),
            payment_status = VALUES(payment_status)
        """,
        (emp_id, pay_month, basic_pay, bonus, deductions, payment_status),
    )
    conn.commit()
    cursor.close()
    conn.close()


def get_salary_by_month(pay_month):
    """READ: every employee's salary record for one month."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT s.salary_id, e.emp_id, e.name, s.pay_month, s.basic_pay,
               s.bonus, s.deductions, s.net_pay, s.payment_status
        FROM salary s
        INNER JOIN employees e ON s.emp_id = e.emp_id
        WHERE s.pay_month = %s
        ORDER BY e.emp_id
        """,
        (pay_month,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def get_employee_salary_history(emp_id):
    """READ: all salary records of one employee, newest first."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT pay_month, basic_pay, bonus, deductions, net_pay, payment_status
        FROM salary
        WHERE emp_id = %s
        ORDER BY pay_month DESC
        """,
        (emp_id,),
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def mark_as_paid(emp_id, pay_month):
    """UPDATE: change a record's status from Pending to Paid."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE salary SET payment_status = 'Paid' WHERE emp_id = %s AND pay_month = %s",
        (emp_id, pay_month),
    )
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed


def get_payroll_summary(pay_month):
    """READ: total payroll figures for one month."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """
        SELECT COUNT(*) AS records,
               COALESCE(SUM(basic_pay), 0)  AS total_basic,
               COALESCE(SUM(bonus), 0)      AS total_bonus,
               COALESCE(SUM(deductions), 0) AS total_deductions,
               COALESCE(SUM(net_pay), 0)    AS total_net
        FROM salary
        WHERE pay_month = %s
        """,
        (pay_month,),
    )
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    return row


def delete_salary_record(emp_id, pay_month):
    """DELETE: remove one salary record."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM salary WHERE emp_id = %s AND pay_month = %s",
        (emp_id, pay_month),
    )
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    return changed
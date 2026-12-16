from modules.salary import (
    add_salary_record, get_salary_by_month, get_employee_salary_history,
    mark_as_paid, get_payroll_summary, delete_salary_record,
)

print("Records for 2026-11-01:", len(get_salary_by_month("2026-11-01")))
print("Payroll summary Nov:", get_payroll_summary("2026-11-01"))

add_salary_record(3, "2026-12-01", 60000, 1000, 2500)
print("Dec records after adding employee 3:", len(get_salary_by_month("2026-12-01")))

print("Marked paid:", mark_as_paid(3, "2026-12-01"))
dec = [r for r in get_salary_by_month("2026-12-01") if r["emp_id"] == 3]
print("Employee 3 Dec:", dec[0]["net_pay"], dec[0]["payment_status"])

print("Employee 1 history rows:", len(get_employee_salary_history(1)))

print("Deleted rows:", delete_salary_record(3, "2026-12-01"))
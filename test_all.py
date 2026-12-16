from modules.employees import get_all_employees, add_employee, delete_employee
from modules.departments import get_all_departments, add_department, delete_department
from modules.attendance import mark_attendance, get_attendance_by_date, delete_attendance
from modules.salary import add_salary_record, get_salary_by_month, delete_salary_record
from modules.auth import authenticate, hash_password, verify_password
import mysql.connector

passed = 0
failed = 0


def check(name, condition):
    global passed, failed
    if condition:
        passed += 1
        print(f"PASS  {name}")
    else:
        failed += 1
        print(f"FAIL  {name}")


# Employees
before = len(get_all_employees())
new_id = add_employee("Temp User", "temp.user@gmail.com", "Male", "2025-01-01", "Tester", 30000, 1)
check("add employee", len(get_all_employees()) == before + 1)

try:
    add_employee("Dup", "temp.user@gmail.com", "Male", "2025-01-01", "Tester", 30000, 1)
    check("duplicate email is rejected", False)
except mysql.connector.IntegrityError:
    check("duplicate email is rejected", True)

try:
    add_employee("Bad Dept", "bad.dept@gmail.com", "Male", "2025-01-01", "Tester", 30000, 999)
    check("invalid department is rejected", False)
except mysql.connector.IntegrityError:
    check("invalid department is rejected", True)

check("delete employee", delete_employee(new_id) == 1)
check("delete missing employee returns 0", delete_employee(99999) == 0)

# Departments
dept_id = add_department("Temp Dept", "Nowhere")
check("add department", any(d["dept_id"] == dept_id for d in get_all_departments()))
check("department with employees cannot be deleted", delete_department(1) == -1)
check("delete empty department", delete_department(dept_id) == 1)

# Attendance
mark_attendance(1, "2026-01-05", "Present", "09:00:00", "18:00:00")
mark_attendance(1, "2026-01-05", "Absent")
rows = get_attendance_by_date("2026-01-05")
check("attendance upsert gives one row", len(rows) == 1 and rows[0]["status"] == "Absent")
check("delete attendance", delete_attendance(1, "2026-01-05") == 1)

# Salary
add_salary_record(1, "2026-01-01", 50000, 2000, 1000)
rec = get_salary_by_month("2026-01-01")[0]
check("net pay is calculated by MySQL", float(rec["net_pay"]) == 51000.0)
check("delete salary record", delete_salary_record(1, "2026-01-01") == 1)

# Passwords
h = hash_password("secret123")
check("password hash is not plain text", h != "secret123" and h.startswith("$2"))
check("correct password verifies", verify_password("secret123", h))
check("wrong password fails", not verify_password("wrong", h))
check("unknown user cannot log in", authenticate("no_such_user_xyz", "x") is None)

print(f"\n{passed} passed, {failed} failed")
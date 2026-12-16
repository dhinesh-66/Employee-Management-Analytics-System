from modules.attendance import (
    mark_attendance, get_attendance_by_date,
    get_employee_attendance, get_monthly_summary, delete_attendance,
)

print("Records on 2026-12-15 before:", len(get_attendance_by_date("2026-12-15")))

mark_attendance(6, "2026-12-15", "Present", "09:00:00", "18:00:00")
print("After marking employee 6:", len(get_attendance_by_date("2026-12-15")))

mark_attendance(6, "2026-12-15", "Absent")
rows = [r for r in get_attendance_by_date("2026-12-15") if r["emp_id"] == 6]
print("Employee 6 status after update:", rows[0]["status"], "| total rows:", len(get_attendance_by_date("2026-12-15")))

print("Employee 1 history rows:", len(get_employee_attendance(1)))

for r in get_monthly_summary(2026, 12)[:3]:
    print(r)

print("Deleted rows:", delete_attendance(6, "2026-12-15"))
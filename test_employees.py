from modules.employees import get_all_employees, add_employee, update_employee, delete_employee

print("All employees:", len(get_all_employees()))

new_id = add_employee("Test User", "testuser@gmail.com", "Male", "2025-01-01", "Tester", 30000, 2)
print("Added employee with ID:", new_id)

print("Updated rows:", update_employee(new_id, "Test User", "testuser@gmail.com", "Male", "2025-01-01", "Senior Tester", 33000, 2, "Active"))

print("Deleted rows:", delete_employee(new_id))

print("All employees now:", len(get_all_employees()))
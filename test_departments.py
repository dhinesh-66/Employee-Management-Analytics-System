from modules.departments import get_all_departments, add_department, update_department, delete_department

for d in get_all_departments():
    print(d)

new_id = add_department("Legal", "Delhi")
print("Added department ID:", new_id)
print("Updated rows:", update_department(new_id, "Legal Affairs", "Delhi"))
print("Delete IT (should be blocked, -1):", delete_department(2))
print("Delete Legal Affairs (should be 1):", delete_department(new_id))
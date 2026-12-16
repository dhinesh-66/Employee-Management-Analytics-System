from datetime import date

import mysql.connector
import pandas as pd
import streamlit as st

from modules.attendance import get_attendance_by_date, get_monthly_summary, mark_attendance
from modules.departments import (
    add_department,
    delete_department,
    get_all_departments,
    update_department,
)
from modules.employees import (
    add_employee,
    delete_employee,
    get_all_employees,
    update_employee,
)
from modules.salary import (
    add_salary_record,
    get_payroll_summary,
    get_salary_by_month,
    mark_as_paid,
)
from analytics.dashboard import analytics_page
from modules.auth import login_screen, logout

st.set_page_config(page_title="Employee Management System", page_icon="👥", layout="wide")

# ---------- Login gate: nothing below runs until the user is logged in ----------
if "user" not in st.session_state:
    login_screen()
    st.stop()

user = st.session_state["user"]

st.sidebar.title("👥 Employee System")
st.sidebar.write(f"Logged in as **{user['username']}** ({user['role']})")
if st.sidebar.button("Log out"):
    logout()

if user["role"] == "Admin":
    pages = ["Home", "Employees", "Departments", "Attendance", "Salary", "Analytics"]
else:
    pages = ["Home", "Analytics"]
page = st.sidebar.radio("Go to", pages)


def home_page():
    st.title("Employee Management & Analytics System")
    employees = get_all_employees()
    departments = get_all_departments()
    df = pd.DataFrame(employees)

    col1, col2, col3 = st.columns(3)
    col1.metric("Total employees", len(employees))
    col2.metric("Departments", len(departments))
    avg_salary = df["salary"].astype(float).mean() if not df.empty else 0
    col3.metric("Average salary", f"₹{avg_salary:,.0f}")

    st.subheader("Departments")
    st.dataframe(pd.DataFrame(departments), width="stretch", hide_index=True)


def employees_page():
    st.title("Employees")
    employees = get_all_employees()
    departments = get_all_departments()
    dept_map = {d["dept_name"]: d["dept_id"] for d in departments}
    dept_names = list(dept_map.keys())
    genders = ["Male", "Female", "Other"]
    statuses = ["Active", "Inactive"]

    tab_view, tab_add, tab_edit, tab_delete = st.tabs(["View", "Add", "Edit", "Delete"])

    with tab_view:
        df = pd.DataFrame(employees)
        if not df.empty:
            df["salary"] = df["salary"].astype(float)
        search = st.text_input("Search by name")
        if search and not df.empty:
            df = df[df["name"].str.contains(search, case=False)]
        st.dataframe(df, width="stretch", hide_index=True)

    with tab_add:
        with st.form("add_form", clear_on_submit=True):
            name = st.text_input("Name")
            email = st.text_input("Email")
            gender = st.selectbox("Gender", genders)
            hire_date = st.date_input("Hire date", value=date.today())
            job_role = st.text_input("Job role")
            salary = st.number_input("Salary", min_value=0.0, step=1000.0)
            dept_name = st.selectbox("Department", dept_names)
            submitted = st.form_submit_button("Add employee")
        if submitted:
            if not name.strip() or not email.strip():
                st.error("Name and email are required.")
            else:
                try:
                    new_id = add_employee(name.strip(), email.strip(), gender, hire_date,
                                          job_role.strip(), salary, dept_map[dept_name])
                    st.success(f"Employee added with ID {new_id}. Press R to refresh the View tab.")
                except mysql.connector.Error as err:
                    st.error(f"Could not add employee: {err.msg}")

    with tab_edit:
        if employees:
            emp = st.selectbox(
                "Choose an employee",
                employees,
                format_func=lambda e: f"{e['emp_id']} - {e['name']}",
                key="edit_select",
            )
            key = emp["emp_id"]
            with st.form(f"edit_form_{key}"):
                name = st.text_input("Name", value=emp["name"])
                email = st.text_input("Email", value=emp["email"])
                gender = st.selectbox("Gender", genders,
                                      index=genders.index(emp["gender"]) if emp["gender"] in genders else 0)
                hire_date = st.date_input("Hire date", value=emp["hire_date"] or date.today())
                job_role = st.text_input("Job role", value=emp["job_role"] or "")
                salary = st.number_input("Salary", min_value=0.0, step=1000.0,
                                         value=float(emp["salary"] or 0))
                dept_index = dept_names.index(emp["dept_name"]) if emp["dept_name"] in dept_names else 0
                dept_name = st.selectbox("Department", dept_names, index=dept_index)
                status = st.selectbox("Status", statuses,
                                      index=statuses.index(emp["status"]) if emp["status"] in statuses else 0)
                saved = st.form_submit_button("Save changes")
            if saved:
                try:
                    update_employee(key, name.strip(), email.strip(), gender, hire_date,
                                    job_role.strip(), salary, dept_map[dept_name], status)
                    st.success("Employee updated. Press R to refresh.")
                except mysql.connector.Error as err:
                    st.error(f"Could not update employee: {err.msg}")

    with tab_delete:
        if employees:
            emp = st.selectbox(
                "Choose an employee to delete",
                employees,
                format_func=lambda e: f"{e['emp_id']} - {e['name']}",
                key="delete_select",
            )
            confirm = st.checkbox("I understand this cannot be undone")
            if st.button("Delete employee", disabled=not confirm):
                try:
                    delete_employee(emp["emp_id"])
                    st.success(f"Deleted {emp['name']}. Press R to refresh.")
                except mysql.connector.Error as err:
                    st.error(f"Could not delete: {err.msg}")


def departments_page():
    st.title("Departments")
    departments = get_all_departments()
    tab_view, tab_add, tab_edit, tab_delete = st.tabs(["View", "Add", "Edit", "Delete"])

    with tab_view:
        st.dataframe(pd.DataFrame(departments), width="stretch", hide_index=True)

    with tab_add:
        with st.form("add_dept", clear_on_submit=True):
            name = st.text_input("Department name")
            location = st.text_input("Location")
            submitted = st.form_submit_button("Add department")
        if submitted:
            if not name.strip():
                st.error("Department name is required.")
            else:
                try:
                    add_department(name.strip(), location.strip())
                    st.success("Department added. Press R to refresh.")
                except mysql.connector.Error as err:
                    st.error(f"Could not add department: {err.msg}")

    with tab_edit:
        dept = st.selectbox("Choose a department", departments,
                            format_func=lambda d: f"{d['dept_id']} - {d['dept_name']}", key="dept_edit")
        with st.form(f"edit_dept_{dept['dept_id']}"):
            name = st.text_input("Department name", value=dept["dept_name"])
            location = st.text_input("Location", value=dept["location"] or "")
            saved = st.form_submit_button("Save changes")
        if saved:
            try:
                update_department(dept["dept_id"], name.strip(), location.strip())
                st.success("Department updated. Press R to refresh.")
            except mysql.connector.Error as err:
                st.error(f"Could not update department: {err.msg}")

    with tab_delete:
        dept = st.selectbox("Choose a department to delete", departments,
                            format_func=lambda d: f"{d['dept_id']} - {d['dept_name']}", key="dept_delete")
        confirm = st.checkbox("I understand this cannot be undone", key="dept_confirm")
        if st.button("Delete department", disabled=not confirm):
            result = delete_department(dept["dept_id"])
            if result == -1:
                st.error("This department still has employees. Move or remove them first.")
            else:
                st.success(f"Deleted {dept['dept_name']}. Press R to refresh.")


def attendance_page():
    st.title("Attendance")
    employees = get_all_employees()
    tab_day, tab_mark, tab_month = st.tabs(["Daily view", "Mark attendance", "Monthly summary"])

    with tab_day:
        day = st.date_input("Date", value=date.today(), key="att_day")
        rows = get_attendance_by_date(day)
        if rows:
            st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
        else:
            st.info("No attendance records for this date.")

    with tab_mark:
        with st.form("mark_form"):
            emp = st.selectbox("Employee", employees,
                               format_func=lambda e: f"{e['emp_id']} - {e['name']}")
            day = st.date_input("Date", value=date.today(), key="att_mark_day")
            status = st.selectbox("Status", ["Present", "Absent", "Leave"])
            check_in = st.time_input("Check-in (used only for Present)")
            check_out = st.time_input("Check-out (used only for Present)")
            submitted = st.form_submit_button("Save attendance")
        if submitted:
            try:
                if status == "Present":
                    mark_attendance(emp["emp_id"], day, status, check_in, check_out)
                else:
                    mark_attendance(emp["emp_id"], day, status)
                st.success("Attendance saved. Press R to refresh the Daily view.")
            except mysql.connector.Error as err:
                st.error(f"Could not save attendance: {err.msg}")

    with tab_month:
        c1, c2 = st.columns(2)
        year = c1.number_input("Year", min_value=2000, max_value=2100, value=date.today().year, step=1)
        month = c2.number_input("Month", min_value=1, max_value=12, value=date.today().month, step=1)
        summary = pd.DataFrame(get_monthly_summary(int(year), int(month)))
        if not summary.empty:
            for col in ["present_days", "absent_days", "leave_days"]:
                summary[col] = summary[col].fillna(0).astype(int)
        st.dataframe(summary, width="stretch", hide_index=True)


def salary_page():
    st.title("Salary")
    employees = get_all_employees()
    c1, c2 = st.columns(2)
    year = c1.number_input("Year", min_value=2000, max_value=2100, value=date.today().year, step=1, key="sal_year")
    month = c2.number_input("Month", min_value=1, max_value=12, value=date.today().month, step=1, key="sal_month")
    pay_month = date(int(year), int(month), 1)

    tab_view, tab_add, tab_paid = st.tabs(["Payroll", "Add / update record", "Mark as paid"])

    with tab_view:
        summary = get_payroll_summary(pay_month)
        m1, m2, m3 = st.columns(3)
        m1.metric("Records", summary["records"])
        m2.metric("Total basic pay", f"₹{float(summary['total_basic']):,.0f}")
        m3.metric("Total net pay", f"₹{float(summary['total_net']):,.0f}")
        rows = pd.DataFrame(get_salary_by_month(pay_month))
        if rows.empty:
            st.info("No salary records for this month.")
        else:
            for col in ["basic_pay", "bonus", "deductions", "net_pay"]:
                rows[col] = rows[col].astype(float)
            st.dataframe(rows, width="stretch", hide_index=True)

    with tab_add:
        with st.form("salary_form"):
            emp = st.selectbox("Employee", employees,
                               format_func=lambda e: f"{e['emp_id']} - {e['name']}")
            basic = st.number_input("Basic pay", min_value=0.0, step=1000.0)
            bonus = st.number_input("Bonus", min_value=0.0, step=500.0)
            deductions = st.number_input("Deductions", min_value=0.0, step=500.0)
            status = st.selectbox("Payment status", ["Pending", "Paid"])
            submitted = st.form_submit_button("Save salary record")
        if submitted:
            try:
                add_salary_record(emp["emp_id"], pay_month, basic, bonus, deductions, status)
                st.success(f"Salary record saved for {pay_month:%B %Y}. Press R to refresh.")
            except mysql.connector.Error as err:
                st.error(f"Could not save record: {err.msg}")

    with tab_paid:
        pending = [r for r in get_salary_by_month(pay_month) if r["payment_status"] == "Pending"]
        if not pending:
            st.info("No pending records for this month.")
        else:
            rec = st.selectbox("Pending record", pending,
                               format_func=lambda r: f"{r['name']} - net ₹{float(r['net_pay']):,.0f}")
            if st.button("Mark as paid"):
                mark_as_paid(rec["emp_id"], pay_month)
                st.success(f"Marked {rec['name']} as paid. Press R to refresh.")


if page == "Home":
    home_page()
elif page == "Employees":
    employees_page()
elif page == "Departments":
    departments_page()
elif page == "Attendance":
    attendance_page()
elif page == "Salary":
    salary_page()
elif page == "Analytics":
    analytics_page()
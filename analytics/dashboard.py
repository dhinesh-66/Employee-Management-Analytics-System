import pandas as pd
import plotly.express as px
import streamlit as st

from database import get_connection


def _query(sql):
    """Run a SELECT query and return the result as a Pandas DataFrame."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(sql)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return pd.DataFrame(rows)


def analytics_page():
    st.title("Analytics Dashboard")

    # ---------- Load data ----------
    emp = _query("""
        SELECT e.emp_id, e.name, e.gender, e.hire_date, e.salary,
               e.status, d.dept_name
        FROM employees e
        LEFT JOIN departments d ON e.dept_id = d.dept_id
    """)
    att = _query("SELECT status, COUNT(*) AS days FROM attendance GROUP BY status")
    pay = _query("""
        SELECT pay_month, SUM(basic_pay) AS total_basic,
               SUM(net_pay) AS total_net, COUNT(*) AS records
        FROM salary
        GROUP BY pay_month
        ORDER BY pay_month
    """)

    if emp.empty:
        st.info("No employee data yet. Add employees to see analytics.")
        return

    # ---------- Clean data ----------
    emp["salary"] = emp["salary"].astype(float)
    emp["hire_date"] = pd.to_datetime(emp["hire_date"])
    emp["dept_name"] = emp["dept_name"].fillna("Unassigned")
    emp["gender"] = emp["gender"].fillna("Not specified")

    # ---------- KPI cards ----------
    active = int((emp["status"] == "Active").sum())
    attendance_rate = 0.0
    if not att.empty:
        att["days"] = att["days"].astype(int)
        attendance_rate = att.loc[att["status"] == "Present", "days"].sum() / att["days"].sum() * 100

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total employees", len(emp))
    k2.metric("Active employees", active)
    k3.metric("Average salary", f"₹{emp['salary'].mean():,.0f}")
    k4.metric("Attendance rate", f"{attendance_rate:.0f}%")

    st.divider()

    # ---------- Row 1: department charts ----------
    c1, c2 = st.columns(2)

    dept_count = emp.groupby("dept_name").size().reset_index(name="employees")
    fig1 = px.bar(dept_count, x="dept_name", y="employees", color="dept_name",
                  title="Employees per department",
                  labels={"dept_name": "Department", "employees": "Employees"})
    fig1.update_layout(showlegend=False)
    c1.plotly_chart(fig1, width="stretch")

    dept_salary = emp.groupby("dept_name")["salary"].mean().reset_index()
    fig2 = px.bar(dept_salary, x="dept_name", y="salary", color="dept_name",
                  title="Average salary per department",
                  labels={"dept_name": "Department", "salary": "Average salary (₹)"})
    fig2.update_layout(showlegend=False)
    c2.plotly_chart(fig2, width="stretch")

    # ---------- Row 2: gender and hiring ----------
    c3, c4 = st.columns(2)

    gender_count = emp.groupby("gender").size().reset_index(name="employees")
    fig3 = px.pie(gender_count, names="gender", values="employees",
                  title="Gender distribution", hole=0.4)
    c3.plotly_chart(fig3, width="stretch")

    emp["hire_year"] = emp["hire_date"].dt.year
    hires = emp.groupby("hire_year").size().reset_index(name="hired")
    fig4 = px.line(hires, x="hire_year", y="hired", markers=True,
                   title="Hiring trend by year",
                   labels={"hire_year": "Year", "hired": "Employees hired"})
    fig4.update_xaxes(dtick=1)
    c4.plotly_chart(fig4, width="stretch")

    # ---------- Row 3: attendance and payroll ----------
    c5, c6 = st.columns(2)

    if att.empty:
        c5.info("No attendance data yet.")
    else:
        fig5 = px.pie(att, names="status", values="days",
                      title="Attendance overview (all records)", hole=0.4,
                      color="status",
                      color_discrete_map={"Present": "#2ca02c", "Absent": "#d62728", "Leave": "#ff7f0e"})
        c5.plotly_chart(fig5, width="stretch")

    if pay.empty:
        c6.info("No salary data yet.")
    else:
        pay["total_net"] = pay["total_net"].astype(float)
        pay["month"] = pd.to_datetime(pay["pay_month"]).dt.strftime("%b %Y")
        fig6 = px.bar(pay, x="month", y="total_net", text_auto=",.0f",
                      title="Total net payroll per month",
                      labels={"month": "Month", "total_net": "Net payroll (₹)"})
        c6.plotly_chart(fig6, width="stretch")

    # ---------- Top earners table ----------
    st.subheader("Top 5 highest paid employees")
    top5 = emp.sort_values("salary", ascending=False).head(5)[["name", "dept_name", "salary"]]
    st.dataframe(top5, width="stretch", hide_index=True)

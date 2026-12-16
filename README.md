# Employee Management & Analytics System

A web-based system for managing employees, departments, attendance and salaries, with an analytics dashboard and role-based admin login.

## Features
- **Employee management:** add, view, search, edit and delete employees (CRUD)
- **Department management:** CRUD with employee counts; departments that still have employees cannot be deleted
- **Attendance:** mark daily attendance (updates instead of duplicating), daily view, monthly summary
- **Salary:** monthly payroll records, net pay calculated by MySQL, mark as paid, payroll totals
- **Analytics dashboard:** KPI cards and interactive Plotly charts (department headcount, average salary, gender split, hiring trend, attendance overview, monthly payroll)
- **Authentication:** bcrypt-hashed passwords, login screen, Admin and Viewer roles

## Tech stack
Python, MySQL, Streamlit, Pandas, Plotly, mysql-connector-python, python-dotenv, bcrypt, Git/GitHub

## Database design
Five tables connected by foreign keys:
`departments` 1—N `employees`, `employees` 1—N `attendance`, `employees` 1—N `salary`, plus a standalone `users` table.
Constraints used: primary keys, foreign keys, UNIQUE, NOT NULL, ENUM, and a generated column (`net_pay`).
The full schema is in `database/schema.sql`.

## Project structure
```text
├── app.py               # Streamlit app and page routing
├── database.py          # MySQL connection
├── create_admin.py      # Creates login users
├── modules/             # employees, departments, attendance, salary, auth
├── analytics/           # dashboard charts
├── database/schema.sql  # Tables and sample data
├── test_all.py          # Automated checks
└── requirements.txt
```

## Setup
1. Clone the repository and open the folder.
2. Create and activate a virtual environment:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install the libraries: `pip install -r requirements.txt`
4. In MySQL Workbench, open and run `database/schema.sql`.
5. Copy `.env.example` to `.env` and enter your MySQL password.
6. Create a login user: `python create_admin.py`
7. Start the app: `streamlit run app.py`

## Testing
`python test_all.py` runs 16 checks covering CRUD, constraints, the attendance upsert, the calculated net pay and password hashing.

## Security notes
- Passwords are hashed with bcrypt (salted), never stored in plain text.
- All SQL uses parameterized queries to prevent SQL injection.
- Database credentials are kept in `.env`, which is excluded from Git.

## Future improvements
Pagination, CSV export, audit logs, deployment to the cloud.
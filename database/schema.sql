CREATE DATABASE IF NOT EXISTS employee_management;
USE employee_management;

CREATE TABLE departments (
    dept_id INT PRIMARY KEY AUTO_INCREMENT,
    dept_name VARCHAR(100) NOT NULL UNIQUE,
    location VARCHAR(100)
);

CREATE TABLE employees (
    emp_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    gender VARCHAR(20),
    hire_date DATE,
    job_role VARCHAR(100),
    salary DECIMAL(10,2),
    dept_id INT,
    status VARCHAR(20) DEFAULT 'Active',
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

CREATE TABLE attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    emp_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM('Present', 'Absent', 'Leave') NOT NULL DEFAULT 'Present',
    check_in TIME,
    check_out TIME,
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id),
    UNIQUE (emp_id, attendance_date)
);

CREATE TABLE salary (
    salary_id INT PRIMARY KEY AUTO_INCREMENT,
    emp_id INT NOT NULL,
    pay_month DATE NOT NULL,
    basic_pay DECIMAL(10,2) NOT NULL,
    bonus DECIMAL(10,2) DEFAULT 0,
    deductions DECIMAL(10,2) DEFAULT 0,
    net_pay DECIMAL(10,2) GENERATED ALWAYS AS (basic_pay + bonus - deductions) STORED,
    payment_status ENUM('Pending', 'Paid') NOT NULL DEFAULT 'Pending',
    FOREIGN KEY (emp_id) REFERENCES employees(emp_id),
    UNIQUE (emp_id, pay_month)
);

CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('Admin', 'Viewer') NOT NULL DEFAULT 'Admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO departments (dept_name, location) VALUES
('HR', 'Hyderabad'), ('IT', 'Bangalore'), ('Finance', 'Mumbai'),
('Marketing', 'Chennai'), ('Sales', 'Pune');

INSERT INTO employees (name, email, gender, hire_date, job_role, salary, dept_id) VALUES
('Rahul', 'rahul@gmail.com', 'Male', '2023-01-10', 'Software Engineer', 55000, 2),
('Priya', 'priya@gmail.com', 'Female', '2022-05-15', 'HR Executive', 40000, 1),
('Arjun', 'arjun@gmail.com', 'Male', '2021-08-20', 'Data Analyst', 60000, 2),
('Sneha', 'sneha@gmail.com', 'Female', '2023-03-12', 'Accountant', 45000, 3),
('Kiran', 'kiran@gmail.com', 'Male', '2020-11-05', 'Marketing Manager', 70000, 4),
('Ananya', 'ananya@gmail.com', 'Female', '2024-01-15', 'Sales Executive', 35000, 5),
('Vikram', 'vikram@gmail.com', 'Male', '2022-09-01', 'Backend Developer', 65000, 2),
('Divya', 'divya@gmail.com', 'Female', '2021-06-10', 'HR Manager', 75000, 1);
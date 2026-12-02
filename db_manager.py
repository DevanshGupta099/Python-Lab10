"""
===============================================================================
CHRIST (Deemed to be University) - Department of Computer Science
Course       : 2MCA-B PYTHON Programming (MCA411-2)
Lab Exercise : Regular Lab Exercise-10
Question No. : Q9 - Develop a Web Application using Streamlit and DB-API
Student Name : Devansh Gupta
Register No. : 2647218
Domain       : Human Resources (HR) & Workforce Analytics
File Name    : db_manager.py
Description  : Database connectivity and parameterized CRUD layer built on
               Python DB-API (sqlite3 and mysql-connector-python) with proper
               cursor/connection lifecycle and transaction management.
===============================================================================
"""

from contextlib import contextmanager
import csv
import datetime
import os
import re
import sqlite3

try:
    import mysql.connector
except ImportError:  # Allows SQLite mode to run even if mysql-connector is absent
    mysql = None
else:
    mysql = mysql.connector

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SQLITE_PATH = os.path.join(BASE_DIR, "hr_workforce.db")
DEFAULT_CSV_PATH = os.path.join(BASE_DIR, "hr_workforce_data.csv")

COLUMNS = [
    "Emp_ID",
    "Name",
    "Age",
    "Department",
    "Role",
    "Experience_Years",
    "Joining_Date",
    "Monthly_Salary",
    "Annual_Salary",
    "Appraisal_Rating",
    "Attendance_Pct",
    "Performance_Score",
    "Overtime",
    "Attrition",
]

DEPARTMENTS = ["Engineering", "Finance", "HR", "Marketing", "R&D", "Sales"]
ROLES = [
    "AI Researcher",
    "Account Manager",
    "Accounts Executive",
    "Algorithm Specialist",
    "Brand Manager",
    "Business Dev Specialist",
    "Content Strategist",
    "Data Scientist",
    "DevOps Engineer",
    "Digital Marketer",
    "Financial Analyst",
    "HR Generalist",
    "HR Operations Analyst",
    "HR Specialist",
    "Payroll Specialist",
    "QA Architect",
    "Regional Sales Lead",
    "Research Scientist",
    "Risk Controller",
    "SEO Specialist",
    "Sales Executive",
    "Senior Developer",
    "Software Engineer",
    "Talent Acquisition Lead",
]

ALLOWED_OPERATORS = {"=", ">=", "<=", "LIKE"}
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,99}$")


def _placeholder(db_type):
    return "?" if db_type == "SQLite" else "%s"


def _validate_identifier(name, label="identifier"):
    if not name or not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", name):
        raise ValueError(
            f"Invalid {label}: '{name}'. Use letters, digits, and underscores only."
        )
    return name


def _table_ref(db_type, table_name):
    tbl = _validate_identifier(table_name, "table name")
    return tbl if db_type == "SQLite" else f"`{tbl}`"


def get_connection(db_type, config=None):
    """Switch between SQLite and MySQL and return a DB-API connection."""
    config = config or {}

    if db_type == "SQLite":
        db_path = config.get("sqlite_path") or DEFAULT_SQLITE_PATH
        return sqlite3.connect(db_path)

    if db_type == "MySQL":
        if mysql is None:
            raise RuntimeError(
                "mysql-connector-python is not installed. Run: pip install mysql-connector-python"
            )
        db_name = _validate_identifier(
            config.get("database", "hr_workforce_db"), "database name"
        )
        conn = mysql.connect(
            host=config.get("host", "127.0.0.1"),
            port=int(config.get("port", 3306)),
            user=config.get("user", "root"),
            password=config.get("password", os.environ.get("MYSQL_PASSWORD", "")),
            autocommit=False,
            connection_timeout=2,
        )
        cur = conn.cursor()
        try:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
            cur.execute(f"USE `{db_name}`")
        finally:
            cur.close()
        return conn

    raise ValueError(f"Unsupported database type: {db_type}")


@contextmanager
def db_cursor(db_type, config=None, transactional=False):
    """Manage DB-API connection, cursor, commit/rollback, and resource cleanup."""
    conn = None
    cur = None
    try:
        conn = get_connection(db_type, config)
        cur = conn.cursor()
        yield conn, cur
        if transactional:
            conn.commit()
    except Exception:
        if transactional and conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def test_connection(db_type, config=None):
    """Verify database connectivity and return a status message."""
    try:
        with db_cursor(db_type, config) as (_, cur):
            if db_type == "SQLite":
                cur.execute(
                    "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
                )
                count = cur.fetchone()[0]
                return True, f"Connected to SQLite ({count} table(s) available)."
            cur.execute("SELECT DATABASE(), VERSION()")
            db_name, version = cur.fetchone()
            return True, f"Connected to MySQL {version} (database: '{db_name}')."
    except Exception as exc:
        return False, f"{db_type} connection error: {exc}"


def validate_employee_record(record, require_emp_id=True):
    """Validate all HR employee fields prior to INSERT or UPDATE."""
    errors = []

    if require_emp_id:
        emp_id = record.get("Emp_ID")
        if not isinstance(emp_id, int) or emp_id < 1:
            errors.append("Emp_ID must be a positive integer (>= 1).")

    name = str(record.get("Name", "")).strip()
    if len(name) < 2:
        errors.append("Name must be at least 2 characters long.")
    elif not NAME_PATTERN.match(name) or not any(ch.isalpha() for ch in name):
        errors.append(
            "Name must start with a letter and contain only letters, spaces, dots, hyphens, or apostrophes."
        )

    age = record.get("Age")
    if not isinstance(age, int) or not (18 <= age <= 80):
        errors.append("Age must be between 18 and 80 years.")

    department = str(record.get("Department", "")).strip()
    if not department:
        errors.append("Department is required.")

    role = str(record.get("Role", "")).strip()
    if not role:
        errors.append("Role is required.")

    exp_years = record.get("Experience_Years")
    if not isinstance(exp_years, int) or not (0 <= exp_years <= 60):
        errors.append("Experience_Years must be between 0 and 60.")
    elif isinstance(age, int) and exp_years > max(0, age - 18):
        errors.append(
            f"Experience_Years ({exp_years}) cannot exceed Age - 18 ({max(0, age - 18)})."
        )

    joining_date_str = str(record.get("Joining_Date", "")).strip()
    try:
        join_dt = datetime.date.fromisoformat(joining_date_str)
        max_future = datetime.date.today() + datetime.timedelta(days=365)
        if join_dt < datetime.date(1970, 1, 1) or join_dt > max_future:
            errors.append("Joining_Date must be between 1970-01-01 and 1 year from today.")
    except ValueError:
        errors.append("Joining_Date must be a valid date in YYYY-MM-DD format.")

    monthly_salary = record.get("Monthly_Salary")
    annual_salary = record.get("Annual_Salary")
    if monthly_salary is None or float(monthly_salary) <= 0:
        errors.append("Monthly_Salary must be greater than 0.")
    if annual_salary is None or float(annual_salary) <= 0:
        errors.append("Annual_Salary must be greater than 0.")
    elif monthly_salary is not None and float(annual_salary) < float(monthly_salary):
        errors.append("Annual_Salary cannot be less than Monthly_Salary.")

    appraisal_rating = record.get("Appraisal_Rating")
    if appraisal_rating is None or not (1.0 <= float(appraisal_rating) <= 5.0):
        errors.append("Appraisal_Rating must be between 1.0 and 5.0.")

    attendance_pct = record.get("Attendance_Pct")
    if attendance_pct is None or not (0.0 <= float(attendance_pct) <= 100.0):
        errors.append("Attendance_Pct must be between 0.0 and 100.0.")

    performance_score = record.get("Performance_Score")
    if performance_score is None or not (0.0 <= float(performance_score) <= 100.0):
        errors.append("Performance_Score must be between 0.0 and 100.0.")

    if record.get("Overtime") not in {"Yes", "No"}:
        errors.append("Overtime must be 'Yes' or 'No'.")

    if record.get("Attrition") not in {"Yes", "No"}:
        errors.append("Attrition must be 'Yes' or 'No'.")

    return len(errors) == 0, errors


def list_tables(db_type, config=None):
    """Return all user tables in the active database."""
    try:
        with db_cursor(db_type, config) as (_, cur):
            if db_type == "SQLite":
                cur.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
                )
            else:
                cur.execute("SHOW TABLES")
            return True, [row[0] for row in cur.fetchall()]
    except Exception:
        return False, []


def create_table(db_type, table_name="employees", config=None):
    """Create the 14-column HR workforce table if it does not already exist."""
    try:
        tbl = _validate_identifier(table_name, "table name")
        with db_cursor(db_type, config, transactional=True) as (_, cur):
            if db_type == "SQLite":
                sql = f"""
                    CREATE TABLE IF NOT EXISTS {tbl} (
                        Emp_ID INTEGER PRIMARY KEY,
                        Name TEXT NOT NULL,
                        Age INTEGER NOT NULL,
                        Department TEXT NOT NULL,
                        Role TEXT NOT NULL,
                        Experience_Years INTEGER NOT NULL,
                        Joining_Date TEXT NOT NULL,
                        Monthly_Salary REAL NOT NULL,
                        Annual_Salary REAL NOT NULL,
                        Appraisal_Rating REAL NOT NULL,
                        Attendance_Pct REAL NOT NULL,
                        Performance_Score REAL NOT NULL,
                        Overtime TEXT NOT NULL,
                        Attrition TEXT NOT NULL
                    )
                """
            else:
                sql = f"""
                    CREATE TABLE IF NOT EXISTS `{tbl}` (
                        Emp_ID INT PRIMARY KEY,
                        Name VARCHAR(100) NOT NULL,
                        Age INT NOT NULL,
                        Department VARCHAR(50) NOT NULL,
                        Role VARCHAR(100) NOT NULL,
                        Experience_Years INT NOT NULL,
                        Joining_Date VARCHAR(20) NOT NULL,
                        Monthly_Salary DOUBLE NOT NULL,
                        Annual_Salary DOUBLE NOT NULL,
                        Appraisal_Rating DOUBLE NOT NULL,
                        Attendance_Pct DOUBLE NOT NULL,
                        Performance_Score DOUBLE NOT NULL,
                        Overtime VARCHAR(10) NOT NULL,
                        Attrition VARCHAR(10) NOT NULL
                    )
                """
            cur.execute(sql)
        return True, f"Table '{tbl}' is ready in {db_type}."
    except Exception as exc:
        return False, f"{db_type} error: {exc}"


def seed_table_from_csv(db_type, table_name, csv_path=DEFAULT_CSV_PATH, config=None):
    """Populate a table from hr_workforce_data.csv, skipping already-present Emp_IDs."""
    if not os.path.exists(csv_path):
        return False, f"CSV file not found: {csv_path}"

    try:
        tbl_ref = _table_ref(db_type, table_name)
        ph = _placeholder(db_type)
        cols = ", ".join(COLUMNS)
        placeholders = ", ".join([ph] * len(COLUMNS))
        insert_sql = f"INSERT INTO {tbl_ref} ({cols}) VALUES ({placeholders})"

        with open(csv_path, mode="r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            csv_rows = list(reader)

        with db_cursor(db_type, config, transactional=True) as (_, cur):
            cur.execute(f"SELECT Emp_ID FROM {tbl_ref}")
            existing_ids = {int(r[0]) for r in cur.fetchall()}

            to_insert = []
            for row in csv_rows:
                emp_id = int(row["Emp_ID"])
                if emp_id in existing_ids:
                    continue
                to_insert.append(
                    (
                        emp_id,
                        row["Name"].strip(),
                        int(row["Age"]),
                        row["Department"].strip(),
                        row["Role"].strip(),
                        int(row["Experience_Years"]),
                        row["Joining_Date"].strip(),
                        float(row["Monthly_Salary"]),
                        float(row["Annual_Salary"]),
                        float(row["Appraisal_Rating"]),
                        float(row["Attendance_Pct"]),
                        float(row["Performance_Score"]),
                        row["Overtime"].strip(),
                        row["Attrition"].strip(),
                    )
                )

            if to_insert:
                cur.executemany(insert_sql, to_insert)

        return (
            True,
            f"Seeded {len(to_insert)} new record(s) into '{table_name}' ({db_type}); skipped {len(csv_rows) - len(to_insert)} existing.",
        )
    except Exception as exc:
        return False, f"Seed failed in {db_type}: {exc}"


def employee_exists(db_type, table_name, emp_id, config=None):
    """Return True if an employee with emp_id already exists in the active table."""
    try:
        tbl_ref = _table_ref(db_type, table_name)
        ph = _placeholder(db_type)
        with db_cursor(db_type, config) as (_, cur):
            cur.execute(f"SELECT 1 FROM {tbl_ref} WHERE Emp_ID = {ph}", (int(emp_id),))
            return cur.fetchone() is not None
    except Exception:
        return False


def get_next_emp_id(db_type, table_name, config=None):
    """Compute the next suggested Emp_ID (MAX(Emp_ID) + 1, or 101 when empty)."""
    try:
        tbl_ref = _table_ref(db_type, table_name)
        with db_cursor(db_type, config) as (_, cur):
            cur.execute(f"SELECT COALESCE(MAX(Emp_ID), 100) + 1 FROM {tbl_ref}")
            return int(cur.fetchone()[0])
    except Exception:
        return 101


def insert_employee(db_type, table_name, record, config=None):
    """Validate and permanently insert a new employee record using parameterized SQL."""
    is_valid, errors = validate_employee_record(record, require_emp_id=True)
    if not is_valid:
        return False, "Validation failed: " + " | ".join(errors)

    try:
        tbl_ref = _table_ref(db_type, table_name)
        ph = _placeholder(db_type)
        cols = ", ".join(COLUMNS)
        placeholders = ", ".join([ph] * len(COLUMNS))
        sql = f"INSERT INTO {tbl_ref} ({cols}) VALUES ({placeholders})"
        values = tuple(record[col] for col in COLUMNS)

        with db_cursor(db_type, config, transactional=True) as (_, cur):
            cur.execute(
                f"SELECT 1 FROM {tbl_ref} WHERE Emp_ID = {ph}", (record["Emp_ID"],)
            )
            if cur.fetchone() is not None:
                raise ValueError(
                    f"Duplicate Emp_ID={record['Emp_ID']}: an employee with this ID already exists in '{table_name}'."
                )
            cur.execute(sql, values)

        return (
            True,
            f"Employee Emp_ID={record['Emp_ID']} ({record['Name']}) saved permanently in '{table_name}' ({db_type}).",
        )
    except ValueError as exc:
        return False, str(exc)
    except Exception as exc:
        return False, f"Insert failed in {db_type}: {exc}"


def _rows_to_dicts(cur):
    col_names = [desc[0] for desc in cur.description]
    return [dict(zip(col_names, row)) for row in cur.fetchall()]


def fetch_all_employees(db_type, table_name, config=None):
    """Retrieve all employee records sorted by Emp_ID."""
    try:
        tbl_ref = _table_ref(db_type, table_name)
        with db_cursor(db_type, config) as (_, cur):
            cur.execute(f"SELECT * FROM {tbl_ref} ORDER BY Emp_ID")
            records = _rows_to_dicts(cur)
        return (
            True,
            f"Retrieved {len(records)} record(s) from '{table_name}' ({db_type}).",
            records,
        )
    except Exception as exc:
        return False, f"Read failed in {db_type}: {exc}", []


def list_employee_summaries(db_type, table_name, config=None):
    """Fetch lightweight Emp_ID, Name, Department, Role rows for record selectors."""
    try:
        tbl_ref = _table_ref(db_type, table_name)
        with db_cursor(db_type, config) as (_, cur):
            cur.execute(
                f"SELECT Emp_ID, Name, Department, Role FROM {tbl_ref} ORDER BY Emp_ID"
            )
            records = _rows_to_dicts(cur)
        return True, f"Loaded {len(records)} employee identifier(s).", records
    except Exception as exc:
        return False, f"Could not load employee IDs from {db_type}: {exc}", []


def fetch_employees_by_condition(
    db_type, table_name, column, value, operator="=", config=None
):
    """Retrieve employee records matching a single parameterized filter condition."""
    if column not in COLUMNS or operator not in ALLOWED_OPERATORS:
        return False, "Invalid filter column or operator.", []

    try:
        tbl_ref = _table_ref(db_type, table_name)
        ph = _placeholder(db_type)
        sql = f"SELECT * FROM {tbl_ref} WHERE {column} {operator} {ph} ORDER BY Emp_ID"
        param = f"%{value}%" if operator == "LIKE" else value

        with db_cursor(db_type, config) as (_, cur):
            cur.execute(sql, (param,))
            records = _rows_to_dicts(cur)
        return (
            True,
            f"Found {len(records)} matching record(s) in '{table_name}' ({db_type}).",
            records,
        )
    except Exception as exc:
        return False, f"Filter query failed in {db_type}: {exc}", []


def fetch_employees_by_filters(
    db_type, table_name, filters=None, search_query="", config=None
):
    """Retrieve records matching multi-criteria filters and/or full-keyword search."""
    filters = filters or {}
    clauses = []
    params = []
    ph = _placeholder(db_type)

    try:
        tbl_ref = _table_ref(db_type, table_name)

        if filters.get("Emp_ID") is not None:
            clauses.append(f"Emp_ID = {ph}")
            params.append(int(filters["Emp_ID"]))

        for exact_col in ("Department", "Role", "Overtime", "Attrition"):
            val = filters.get(exact_col)
            if val and val != "All":
                clauses.append(f"{exact_col} = {ph}")
                params.append(val)

        if filters.get("min_salary") is not None and float(filters["min_salary"]) > 0:
            clauses.append(f"Monthly_Salary >= {ph}")
            params.append(float(filters["min_salary"]))

        if filters.get("max_salary") is not None and float(filters["max_salary"]) > 0:
            clauses.append(f"Monthly_Salary <= {ph}")
            params.append(float(filters["max_salary"]))

        if (
            filters.get("min_performance") is not None
            and float(filters["min_performance"]) > 0
        ):
            clauses.append(f"Performance_Score >= {ph}")
            params.append(float(filters["min_performance"]))

        if (
            filters.get("min_rating") is not None
            and float(filters["min_rating"]) > 1.0
        ):
            clauses.append(f"Appraisal_Rating >= {ph}")
            params.append(float(filters["min_rating"]))

        kw = (search_query or "").strip()
        if kw:
            cast_type = "TEXT" if db_type == "SQLite" else "CHAR"
            pattern = f"%{kw.lower()}%"
            clauses.append(
                f"(LOWER(CAST(Emp_ID AS {cast_type})) LIKE {ph} "
                f"OR LOWER(Name) LIKE {ph} "
                f"OR LOWER(Department) LIKE {ph} "
                f"OR LOWER(Role) LIKE {ph})"
            )
            params.extend([pattern, pattern, pattern, pattern])

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = f"SELECT * FROM {tbl_ref} {where_sql} ORDER BY Emp_ID"

        with db_cursor(db_type, config) as (_, cur):
            cur.execute(sql, tuple(params))
            records = _rows_to_dicts(cur)

        return (
            True,
            f"Found {len(records)} matching record(s) in '{table_name}' ({db_type}).",
            records,
        )
    except Exception as exc:
        return False, f"Search/filter query failed in {db_type}: {exc}", []


def search_employees(db_type, table_name, query_text, config=None):
    """Search employee records by keyword across Emp_ID, Name, Department, and Role."""
    return fetch_employees_by_filters(
        db_type, table_name, filters=None, search_query=query_text, config=config
    )


def fetch_employee_by_id(db_type, table_name, emp_id, config=None):
    """Fetch a single employee record by unique Emp_ID."""
    ok, msg, rows = fetch_employees_by_condition(
        db_type, table_name, "Emp_ID", int(emp_id), "=", config
    )
    if not ok:
        return False, msg, None
    if not rows:
        return (
            False,
            f"No employee found with Emp_ID={emp_id} in '{table_name}' ({db_type}).",
            None,
        )
    return True, f"Loaded employee Emp_ID={emp_id} from '{table_name}' ({db_type}).", rows[0]


def update_employee(db_type, table_name, emp_id, record, config=None):
    """Validate and update an existing employee record by Emp_ID."""
    is_valid, errors = validate_employee_record(record, require_emp_id=False)
    if not is_valid:
        return False, "Validation failed: " + " | ".join(errors)

    try:
        tbl_ref = _table_ref(db_type, table_name)
        ph = _placeholder(db_type)
        update_cols = [col for col in COLUMNS if col != "Emp_ID"]
        set_clause = ", ".join(f"{col} = {ph}" for col in update_cols)
        sql = f"UPDATE {tbl_ref} SET {set_clause} WHERE Emp_ID = {ph}"
        values = [record[col] for col in update_cols] + [int(emp_id)]

        with db_cursor(db_type, config, transactional=True) as (_, cur):
            cur.execute(sql, tuple(values))
            if cur.rowcount == 0:
                raise LookupError(
                    f"No record found with Emp_ID={emp_id} in '{table_name}' ({db_type})."
                )
        return (
            True,
            f"Employee Emp_ID={emp_id} ({record['Name']}) updated permanently in '{table_name}' ({db_type}).",
        )
    except LookupError as exc:
        return False, str(exc)
    except Exception as exc:
        return False, f"Update failed in {db_type}: {exc}"


def delete_employee(db_type, table_name, emp_id, config=None):
    """Delete an existing employee record by Emp_ID with transaction rollback on miss."""
    try:
        tbl_ref = _table_ref(db_type, table_name)
        ph = _placeholder(db_type)
        with db_cursor(db_type, config, transactional=True) as (_, cur):
            cur.execute(f"DELETE FROM {tbl_ref} WHERE Emp_ID = {ph}", (int(emp_id),))
            if cur.rowcount == 0:
                raise LookupError(
                    f"No record found with Emp_ID={emp_id} in '{table_name}' ({db_type})."
                )
        return (
            True,
            f"Employee Emp_ID={emp_id} deleted permanently from '{table_name}' ({db_type}).",
        )
    except LookupError as exc:
        return False, str(exc)
    except Exception as exc:
        return False, f"Delete failed in {db_type}: {exc}"

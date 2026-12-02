# Regular Lab Exercise-10 (Q9): HR Workforce CRUD Web Application (Streamlit + DB-API)

**Course:** 2MCA-B PYTHON Programming (MCA411-2)  
**Institution:** CHRIST (Deemed to be University), Bangalore — Department of Computer Science  
**Student Name:** Devansh Gupta  
**Register No:** 2647218  
**Domain:** Human Resources (HR) & Workforce Analytics  
**GitHub Repository:** [github.com/DevanshGupta099/Python-Lab10](https://github.com/DevanshGupta099/Python-Lab10)  
https://2647218devanshguptalab10.streamlit.app/?db=SQLite&table=employees&view=read

---

## Overview

An interactive web application built with **Python Streamlit** and **Python DB-API** (`sqlite3` and `mysql-connector-python`) to perform complete **Create, Read, Update, and Delete (CRUD)** operations on the HR Workforce Analytics database. Users manage employee records exclusively through structured web components—forms, dropdown selectors, search bars, conditional filters, and deletion confirmation prompts—without executing raw SQL queries manually.

---

## Key Features & Architecture

### 1. Dual Database Connectivity (`db_manager.py`)
- **Supported Backends:** Switch dynamically between **SQLite** (`hr_workforce.db`) and **MySQL 8.0** (`hr_workforce_db`) from the sidebar.
- **Connection & Cursor Lifecycle:** Managed via a `@contextmanager` (`db_cursor`) that acquires connections, opens cursors, commits successful write transactions (`conn.commit()`), rolls back on errors or zero-row misses (`conn.rollback()`), and guarantees `cur.close()` and `conn.close()` in a `finally:` block.
- **SQL Injection Protection:** All `INSERT`, `SELECT`, `UPDATE`, and `DELETE` queries use DB-API parameterization (`?` for SQLite, `%s` for MySQL), paired with strict identifier regex validation and operator allowlists.

### 2. Interactive CRUD Workflows (`app.py`)
- **Create Record:** 14-field Streamlit form (`st.form`) with comprehensive pre-insert validation (`Emp_ID` uniqueness, name pattern, `Age` vs `Experience_Years` sanity check, salary consistency, rating/percentage bounds) and automatic `Emp_ID` suggestion.
- **Read & Search:** Live executive KPI metrics (`Total Employees`, `Active Staff`, `Avg Monthly Salary`, `Avg Performance Score`), keyword search across `Emp_ID`, `Name`, `Department`, and `Role`, multi-criteria conditional retrieval (`Department`, `Role`, `Overtime`, `Attrition`, `Min Monthly Salary`, `Min Performance Score`, `Exact Emp_ID`), empty-result feedback, and CSV export.
- **Update Record:** Select any existing employee by unique `Emp_ID` from a dynamic dropdown, edit pre-populated fields in a form, validate changes, and commit updates with instant confirmation feedback.
- **Delete Record:** Select an employee by `Emp_ID`, review a full record preview card, tick the mandatory confirmation checkbox, and permanently remove the record with transaction safety.

---

## Project Structure

```text
Lab 10/
├── app.py                   # Streamlit web interface (Navigation + CRUD Views)
├── db_manager.py            # Modular Python DB-API layer (SQLite & MySQL)
├── hr_workforce.db          # Existing SQLite database (employees table + 251 records)
├── hr_workforce_data.csv    # 250-record HR dataset for seeding fresh tables
├── schema.sql               # SQLite & MySQL DDL schema and sample SQL
├── requirements.txt         # Python dependencies
├── .streamlit/
│   └── config.toml          # Streamlit light theme & server settings
├── screenshots/             # Screenshots demonstrating CRUD operations
├── .gitignore
└── README.md                # Setup & usage documentation
```

---

## Database Schema (14 Attributes)

| Column Name | SQLite Type | MySQL Type | Constraints / Description |
| :--- | :--- | :--- | :--- |
| `Emp_ID` | `INTEGER` | `INT` | `PRIMARY KEY` — Unique employee ID |
| `Name` | `TEXT` | `VARCHAR(100)` | `NOT NULL` — Employee full name |
| `Age` | `INTEGER` | `INT` | `NOT NULL` — Employee age (18–80) |
| `Department` | `TEXT` | `VARCHAR(50)` | `NOT NULL` — Department name |
| `Role` | `TEXT` | `VARCHAR(100)` | `NOT NULL` — Job designation |
| `Experience_Years` | `INTEGER` | `INT` | `NOT NULL` — Total experience in years |
| `Joining_Date` | `TEXT` | `VARCHAR(20)` | `NOT NULL` — ISO date (`YYYY-MM-DD`) |
| `Monthly_Salary` | `REAL` | `DOUBLE` | `NOT NULL` — Monthly compensation (INR) |
| `Annual_Salary` | `REAL` | `DOUBLE` | `NOT NULL` — Annual compensation (INR) |
| `Appraisal_Rating` | `REAL` | `DOUBLE` | `NOT NULL` — Rating (`1.0` to `5.0`) |
| `Attendance_Pct` | `REAL` | `DOUBLE` | `NOT NULL` — Attendance % (`0` to `100`) |
| `Performance_Score` | `REAL` | `DOUBLE` | `NOT NULL` — Composite score (`0` to `100`) |
| `Overtime` | `TEXT` | `VARCHAR(10)` | `NOT NULL` — `'Yes'` or `'No'` |
| `Attrition` | `TEXT` | `VARCHAR(10)` | `NOT NULL` — `'Yes'` or `'No'` |

See [`schema.sql`](schema.sql) for the full DDL statements.

---

## Setup & Execution Instructions

### 1. Prerequisites
- Python **3.10+**
- Optional (for MySQL mode): **MySQL Server 8.0** running locally on port `3306`

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Database
- **SQLite (Ready Out-of-the-Box):** Uses `hr_workforce.db` in this directory automatically.
- **MySQL 8.0:**
  1. Ensure the `MySQL80` service is running.
  2. Run `schema.sql` (or enter credentials in the sidebar and click **Create Table** -> `employees`).
  3. Optionally set an environment variable before launching:
     ```powershell
     $env:MYSQL_PASSWORD = "your_mysql_password"
     ```
  4. Use **Data Utilities -> Seed Sample HR Data (CSV)** in the sidebar to populate all 250 HR records in one click.

### 4. Run the Streamlit Web Application
```bash
python -m streamlit run app.py
```
Open the local browser URL displayed in the terminal:
- **Local Web App URL:** `http://localhost:8501`

### 5. Deploy to Streamlit Community Cloud (Optional Public URL)
1. Push this directory to a GitHub repository (`app.py` as entrypoint, `requirements.txt` at root).
2. Connect the repository at [share.streamlit.io](https://share.streamlit.io/) to obtain a public `https://*.streamlit.app` URL.

---

## Screenshots

| Operation | Preview File |
| :--- | :--- |
| **Read, Search & Conditional Filter** | `screenshots/01_read_search_filter.png` |
| **Create Record (Form & Validation)** | `screenshots/02_create_record.png` |
| **Update Record (ID Selector & Form)** | `screenshots/03_update_record.png` |
| **Delete Record (Preview & Confirmation)** | `screenshots/04_delete_confirmation.png` |
| **Database Switcher (MySQL Connectivity)** | `screenshots/05_mysql_switcher.png` |

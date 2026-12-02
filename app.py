"""
===============================================================================
CHRIST (Deemed to be University) - Department of Computer Science
Course       : 2MCA-B PYTHON Programming (MCA411-2)
Lab Exercise : Regular Lab Exercise-10
Question No. : Q9 - Develop a Web Application using Streamlit and DB-API
Student Name : Devansh Gupta
Register No. : 2647218
Domain       : Human Resources (HR) & Workforce Analytics
File Name    : app.py
Description  : Interactive Streamlit web application backed by Python DB-API
               (SQLite & MySQL) providing full CRUD operations, validation,
               search, conditional retrieval, and confirmation dialogs.
===============================================================================
"""

import datetime
import importlib
import os
import pandas as pd
import streamlit as st

import db_manager

importlib.reload(db_manager)
from db_manager import (  # noqa: E402
    DEFAULT_SQLITE_PATH,
    DEPARTMENTS,
    ROLES,
    create_table,
    delete_employee,
    fetch_all_employees,
    fetch_employee_by_id,
    fetch_employees_by_filters,
    get_next_emp_id,
    insert_employee,
    list_employee_summaries,
    list_tables,
    seed_table_from_csv,
    test_connection,
    update_employee,
    validate_employee_record,
)

VIEW_MAP = {
    "read": "Read & Search",
    "create": "Create Record",
    "update": "Update Record",
    "delete": "Delete Record",
}
REVERSE_VIEW_MAP = {label: slug for slug, label in VIEW_MAP.items()}


def _handle_db_error_message(msg, table_name, db_type):
    """Display friendly guidance for missing tables or missing MySQL credentials."""
    lower = msg.lower()
    if "no such table" in lower or "doesn't exist" in lower:
        st.info(
            f"Table '{table_name}' does not exist yet in {db_type}. "
            "Use 'Create New Table' in the sidebar to initialize it."
        )
    elif "using password: no" in lower or "access denied" in lower:
        st.info(
            "Enter valid MySQL credentials in the sidebar (or set MYSQL_PASSWORD) to connect."
        )
    else:
        st.error(msg)


def _format_summary_option(summary_row):
    return (
        f"{summary_row['Emp_ID']} — {summary_row['Name']} "
        f"({summary_row['Department']} | {summary_row['Role']})"
    )


def employee_form_inputs(defaults=None, include_emp_id=True, key_prefix="create"):
    """Render standardized 14-attribute HR employee inputs for Create and Update forms."""
    defaults = defaults or {}
    col1, col2 = st.columns(2)

    with col1:
        emp_id = None
        if include_emp_id:
            emp_id = int(
                st.number_input(
                    "Emp_ID *",
                    min_value=1,
                    step=1,
                    value=int(defaults.get("Emp_ID", 101)),
                    key=f"{key_prefix}_emp_id",
                )
            )
        name = st.text_input(
            "Full Name *",
            value=str(defaults.get("Name", "")),
            placeholder="e.g. Aarav Sharma",
            key=f"{key_prefix}_name",
        )
        age = int(
            st.number_input(
                "Age *",
                min_value=18,
                max_value=80,
                step=1,
                value=int(defaults.get("Age", 28)),
                key=f"{key_prefix}_age",
            )
        )

        dept_val = str(defaults.get("Department", DEPARTMENTS[0]))
        dept_opts = DEPARTMENTS if dept_val in DEPARTMENTS else [dept_val] + DEPARTMENTS
        department = st.selectbox(
            "Department *",
            dept_opts,
            index=dept_opts.index(dept_val),
            key=f"{key_prefix}_dept",
        )

        role_val = str(defaults.get("Role", ROLES[0]))
        role_opts = ROLES if role_val in ROLES else [role_val] + ROLES
        role = st.selectbox(
            "Role *",
            role_opts,
            index=role_opts.index(role_val),
            key=f"{key_prefix}_role",
        )

        exp_years = int(
            st.number_input(
                "Experience_Years *",
                min_value=0,
                max_value=60,
                step=1,
                value=int(defaults.get("Experience_Years", 3)),
                key=f"{key_prefix}_exp",
            )
        )

        raw_date = str(defaults.get("Joining_Date", ""))
        try:
            date_val = datetime.date.fromisoformat(raw_date)
        except ValueError:
            date_val = datetime.date.today()
        joining_date = st.date_input(
            "Joining_Date *",
            value=date_val,
            key=f"{key_prefix}_join",
        ).strftime("%Y-%m-%d")

    with col2:
        monthly_salary = float(
            st.number_input(
                "Monthly_Salary (INR) *",
                min_value=0.0,
                step=500.0,
                value=float(defaults.get("Monthly_Salary", 60000.0)),
                key=f"{key_prefix}_msal",
            )
        )
        annual_salary = float(
            st.number_input(
                "Annual_Salary (INR) *",
                min_value=0.0,
                step=5000.0,
                value=float(defaults.get("Annual_Salary", 720000.0)),
                key=f"{key_prefix}_asal",
            )
        )
        appraisal_rating = float(
            st.number_input(
                "Appraisal_Rating (1.0 - 5.0) *",
                min_value=1.0,
                max_value=5.0,
                step=0.1,
                value=float(defaults.get("Appraisal_Rating", 4.0)),
                key=f"{key_prefix}_rating",
            )
        )
        attendance_pct = float(
            st.number_input(
                "Attendance_Pct (0 - 100) *",
                min_value=0.0,
                max_value=100.0,
                step=0.5,
                value=float(defaults.get("Attendance_Pct", 92.0)),
                key=f"{key_prefix}_att",
            )
        )
        performance_score = float(
            st.number_input(
                "Performance_Score (0 - 100) *",
                min_value=0.0,
                max_value=100.0,
                step=0.5,
                value=float(defaults.get("Performance_Score", 84.0)),
                key=f"{key_prefix}_perf",
            )
        )
        overtime_opts = ["No", "Yes"]
        ot_val = str(defaults.get("Overtime", "No"))
        overtime = st.selectbox(
            "Overtime *",
            overtime_opts,
            index=overtime_opts.index(ot_val) if ot_val in overtime_opts else 0,
            key=f"{key_prefix}_ot",
        )
        attrition_opts = ["No", "Yes"]
        att_val = str(defaults.get("Attrition", "No"))
        attrition = st.selectbox(
            "Attrition *",
            attrition_opts,
            index=attrition_opts.index(att_val) if att_val in attrition_opts else 0,
            key=f"{key_prefix}_attr",
        )

    record = {
        "Name": name.strip(),
        "Age": age,
        "Department": department,
        "Role": role,
        "Experience_Years": exp_years,
        "Joining_Date": joining_date,
        "Monthly_Salary": monthly_salary,
        "Annual_Salary": annual_salary,
        "Appraisal_Rating": appraisal_rating,
        "Attendance_Pct": attendance_pct,
        "Performance_Score": performance_score,
        "Overtime": overtime,
        "Attrition": attrition,
    }
    if include_emp_id:
        record["Emp_ID"] = emp_id
    return record


def render_sidebar():
    """Render Database Switcher (SQLite/MySQL), connection test, and table management."""
    st.sidebar.header("Database Connectivity")
    db_options = ["SQLite", "MySQL"]
    default_db = st.query_params.get("db", "SQLite")
    db_index = db_options.index(default_db) if default_db in db_options else 0
    db_type = st.sidebar.radio("Select Database Engine", db_options, index=db_index)
    st.query_params["db"] = db_type

    if db_type == "SQLite":
        sqlite_path = st.sidebar.text_input(
            "SQLite Database File", value=DEFAULT_SQLITE_PATH
        )
        config = {"sqlite_path": sqlite_path}
    else:
        host = st.sidebar.text_input("MySQL Host", value="127.0.0.1")
        port = st.sidebar.number_input("MySQL Port", value=3306, step=1)
        user = st.sidebar.text_input("MySQL User", value="root")
        password = st.sidebar.text_input(
            "MySQL Password",
            type="password",
            value=os.environ.get("MYSQL_PASSWORD", ""),
        )
        database = st.sidebar.text_input("MySQL Database", value="hr_workforce_db")
        config = {
            "host": host,
            "port": int(port),
            "user": user,
            "password": password,
            "database": database,
        }

    if st.sidebar.button("Test Connection", width="stretch"):
        ok_conn, msg_conn = test_connection(db_type, config)
        if ok_conn:
            st.sidebar.success(msg_conn)
        else:
            st.sidebar.error(msg_conn)

    st.sidebar.divider()
    st.sidebar.header("Table Setup")

    if "table_flash" in st.session_state:
        ok_tf, msg_tf = st.session_state.pop("table_flash")
        if ok_tf:
            st.sidebar.success(msg_tf)
        else:
            st.sidebar.error(msg_tf)

    ok_tables, existing_tables = list_tables(db_type, config)

    new_table_name = st.sidebar.text_input(
        "Create New Table", placeholder="e.g. employees_2026"
    ).strip()
    if st.sidebar.button("Create Table", width="stretch"):
        ok, msg = create_table(db_type, new_table_name, config)
        if ok:
            st.query_params["table"] = new_table_name
            st.session_state["table_select"] = new_table_name
            st.session_state["table_flash"] = (True, msg)
            st.rerun()
        else:
            st.sidebar.error(msg)

    if existing_tables:
        qp_table = st.query_params.get("table")
        default_tbl = "employees" if "employees" in existing_tables else existing_tables[0]
        if st.session_state.get("table_select") not in existing_tables:
            st.session_state["table_select"] = (
                qp_table if qp_table in existing_tables else default_tbl
            )
        table_name = st.sidebar.selectbox(
            "Active Table", existing_tables, key="table_select"
        )
        st.query_params["table"] = table_name
    else:
        table_name = new_table_name or st.query_params.get("table", "employees")
        if ok_tables:
            st.sidebar.info(
                "No tables found yet. Create a table above (e.g. 'employees') to begin."
            )
        else:
            st.sidebar.warning(
                f"{db_type} is not connected yet. Check connection settings above."
            )

    with st.sidebar.expander("Data Utilities"):
        st.caption("Populate the active table with the 250-record HR workforce dataset.")
        if st.button("Seed Sample HR Data (CSV)", width="stretch"):
            ok_seed, msg_seed = seed_table_from_csv(
                db_type, table_name, config=config
            )
            st.session_state["table_flash"] = (ok_seed, msg_seed)
            st.rerun()

    return db_type, config, table_name, ok_tables


def _reset_read_filters():
    st.session_state["read_search"] = ""
    st.session_state["filter_emp_id"] = 0
    st.session_state["filter_dept"] = "All"
    st.session_state["filter_role"] = "All"
    st.session_state["filter_ot"] = "All"
    st.session_state["filter_attr"] = "All"
    st.session_state["filter_min_sal"] = 0.0
    st.session_state["filter_min_perf"] = 0.0


def render_read_view(db_type, table_name, config):
    """Display KPIs, search bar, conditional filters, and interactive employee table."""
    st.subheader(f"Read, Search & Filter Records — `{table_name}`")

    ok_all, msg_all, all_rows = fetch_all_employees(db_type, table_name, config)
    if not ok_all:
        _handle_db_error_message(msg_all, table_name, db_type)
        return

    total_count = len(all_rows)
    if total_count == 0:
        st.warning(
            f"No records found in '{table_name}' ({db_type}). "
            "Use 'Create Record' or 'Data Utilities -> Seed Sample HR Data (CSV)' in the sidebar."
        )
        return

    df_all = pd.DataFrame(all_rows)
    active_count = int((df_all["Attrition"] == "No").sum())
    avg_salary = float(df_all["Monthly_Salary"].mean())
    avg_perf = float(df_all["Performance_Score"].mean())

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Employees", f"{total_count}")
    k2.metric("Active Staff", f"{active_count}")
    k3.metric("Avg Monthly Salary", f"INR {avg_salary:,.0f}")
    k4.metric("Avg Performance Score", f"{avg_perf:.1f} / 100")

    st.divider()

    scol1, scol2 = st.columns([4, 1])
    with scol1:
        search_query = st.text_input(
            "Search Records (by Emp_ID, Name, Department, or Role)",
            placeholder="Type a name, Emp_ID, department, or job title...",
            key="read_search",
        )
    with scol2:
        st.write("")
        st.write("")
        st.button(
            "Reset Filters",
            on_click=_reset_read_filters,
            width="stretch",
            key="reset_filters_btn",
        )

    with st.expander("Conditional Retrieval (Filter by Criteria)", expanded=True):
        f1, f2, f3, f4 = st.columns(4)
        with f1:
            dept_filter = st.selectbox(
                "Department", ["All"] + DEPARTMENTS, key="filter_dept"
            )
            emp_id_filter = int(
                st.number_input(
                    "Exact Emp_ID (0 = All)",
                    min_value=0,
                    step=1,
                    value=0,
                    key="filter_emp_id",
                )
            )
        with f2:
            role_filter = st.selectbox("Role", ["All"] + ROLES, key="filter_role")
            min_sal = float(
                st.number_input(
                    "Min Monthly Salary",
                    min_value=0.0,
                    step=5000.0,
                    value=0.0,
                    key="filter_min_sal",
                )
            )
        with f3:
            ot_filter = st.selectbox("Overtime", ["All", "Yes", "No"], key="filter_ot")
            min_perf = float(
                st.number_input(
                    "Min Performance Score",
                    min_value=0.0,
                    max_value=100.0,
                    step=5.0,
                    value=0.0,
                    key="filter_min_perf",
                )
            )
        with f4:
            attr_filter = st.selectbox(
                "Attrition", ["All", "No", "Yes"], key="filter_attr"
            )

    filters = {
        "Emp_ID": emp_id_filter if emp_id_filter > 0 else None,
        "Department": dept_filter,
        "Role": role_filter,
        "Overtime": ot_filter,
        "Attrition": attr_filter,
        "min_salary": min_sal,
        "min_performance": min_perf,
    }

    ok_f, msg_f, filtered_rows = fetch_employees_by_filters(
        db_type, table_name, filters=filters, search_query=search_query, config=config
    )
    if not ok_f:
        st.error(msg_f)
        return

    if not filtered_rows:
        st.warning("No records found matching your search or filter criteria.")
        return

    st.info(f"Showing {len(filtered_rows)} of {total_count} record(s) from `{table_name}` ({db_type}).")
    df_filtered = pd.DataFrame(filtered_rows)
    st.dataframe(df_filtered, width="stretch", hide_index=True)

    csv_bytes = df_filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Export Displayed Records as CSV",
        data=csv_bytes,
        file_name=f"{table_name}_filtered.csv",
        mime="text/csv",
    )


def render_create_view(db_type, table_name, config):
    """Render validated Create form to insert a new HR employee record."""
    st.subheader(f"Create New Employee Record — `{table_name}`")
    st.caption(
        "Fields marked with * are mandatory and validated before executing the parameterized INSERT statement."
    )

    if "create_flash" in st.session_state:
        ok_cf, msg_cf = st.session_state.pop("create_flash")
        if ok_cf:
            st.success(msg_cf)
        else:
            st.error(msg_cf)

    nonce = st.session_state.get("create_nonce", 0)
    suggested_id = get_next_emp_id(db_type, table_name, config)

    with st.form(key=f"create_form_{nonce}"):
        new_record = employee_form_inputs(
            defaults={"Emp_ID": suggested_id},
            include_emp_id=True,
            key_prefix=f"create_{nonce}",
        )
        submitted = st.form_submit_button("Insert Employee Record", type="primary")

    if submitted:
        is_valid, errors = validate_employee_record(new_record, require_emp_id=True)
        if not is_valid:
            st.error("Please fix the following validation error(s):\n- " + "\n- ".join(errors))
            return

        ok_ins, msg_ins = insert_employee(db_type, table_name, new_record, config)
        if ok_ins:
            st.session_state["create_nonce"] = nonce + 1
            st.session_state["create_flash"] = (True, msg_ins)
            st.rerun()
        else:
            st.error(msg_ins)


def render_update_view(db_type, table_name, config):
    """Allow selecting an employee by Emp_ID, editing details, and committing updates."""
    st.subheader(f"Update Existing Employee Record — `{table_name}`")

    if "update_flash" in st.session_state:
        ok_uf, msg_uf = st.session_state.pop("update_flash")
        if ok_uf:
            st.success(msg_uf)
        else:
            st.error(msg_uf)

    ok_sum, msg_sum, summaries = list_employee_summaries(db_type, table_name, config)
    if not ok_sum:
        _handle_db_error_message(msg_sum, table_name, db_type)
        return

    if not summaries:
        st.info(f"No records found in '{table_name}' ({db_type}) to update.")
        return

    label_map = {row["Emp_ID"]: _format_summary_option(row) for row in summaries}
    selected_id = st.selectbox(
        "Select Employee by Unique Identifier (Emp_ID)",
        options=list(label_map.keys()),
        format_func=lambda eid: label_map[eid],
        key=f"upd_select_{db_type}_{table_name}",
    )

    ok_emp, msg_emp, row = fetch_employee_by_id(db_type, table_name, selected_id, config)
    if not ok_emp or not row:
        st.error(msg_emp)
        return

    st.caption(
        f"Editing **Emp_ID = {selected_id}** (`{row['Name']}` — {row['Department']} / {row['Role']})"
    )

    with st.form(key=f"update_form_{db_type}_{table_name}_{selected_id}"):
        updated_data = employee_form_inputs(
            defaults=row,
            include_emp_id=False,
            key_prefix=f"upd_{db_type}_{table_name}_{selected_id}",
        )
        save_btn = st.form_submit_button("Save Updated Record", type="primary")

    if save_btn:
        is_valid, errors = validate_employee_record(updated_data, require_emp_id=False)
        if not is_valid:
            st.error("Please fix the following validation error(s):\n- " + "\n- ".join(errors))
            return

        ok_save, msg_save = update_employee(
            db_type, table_name, selected_id, updated_data, config
        )
        if ok_save:
            st.session_state["update_flash"] = (True, msg_save)
            st.rerun()
        else:
            st.error(msg_save)


def render_delete_view(db_type, table_name, config):
    """Allow selecting an employee by Emp_ID and require explicit confirmation before deletion."""
    st.subheader(f"Delete Employee Record — `{table_name}`")

    if "delete_flash" in st.session_state:
        ok_df, msg_df = st.session_state.pop("delete_flash")
        if ok_df:
            st.success(msg_df)
        else:
            st.error(msg_df)

    ok_sum, msg_sum, summaries = list_employee_summaries(db_type, table_name, config)
    if not ok_sum:
        _handle_db_error_message(msg_sum, table_name, db_type)
        return

    if not summaries:
        st.info(f"No records found in '{table_name}' ({db_type}) to delete.")
        return

    label_map = {row["Emp_ID"]: _format_summary_option(row) for row in summaries}
    selected_id = st.selectbox(
        "Select Employee by Unique Identifier (Emp_ID)",
        options=list(label_map.keys()),
        format_func=lambda eid: label_map[eid],
        key=f"del_select_{db_type}_{table_name}",
    )

    ok_emp, msg_emp, record = fetch_employee_by_id(
        db_type, table_name, selected_id, config
    )
    if not ok_emp or not record:
        st.error(msg_emp)
        return

    with st.container(border=True):
        st.markdown(f"#### Record Preview — `Emp_ID: {record['Emp_ID']}`")
        c1, c2, c3 = st.columns(3)
        c1.write(f"**Name:** {record['Name']}")
        c1.write(f"**Age:** {record['Age']} yrs")
        c1.write(f"**Joining Date:** {record['Joining_Date']}")
        c2.write(f"**Department:** {record['Department']}")
        c2.write(f"**Role:** {record['Role']}")
        c2.write(f"**Experience:** {record['Experience_Years']} yrs")
        c3.write(f"**Monthly Salary:** INR {record['Monthly_Salary']:,.2f}")
        c3.write(f"**Performance Score:** {record['Performance_Score']}")
        c3.write(f"**Overtime / Attrition:** {record['Overtime']} / {record['Attrition']}")

    st.warning(
        f"Warning: Deleting Emp_ID={selected_id} ({record['Name']}) from '{table_name}' ({db_type}) is permanent and cannot be undone."
    )
    confirmed = st.checkbox(
        f"I confirm that I want to permanently delete Emp_ID={selected_id} ({record['Name']}).",
        key=f"confirm_del_{db_type}_{table_name}_{selected_id}",
    )

    if st.button(
        "Delete Record Permanently",
        type="primary",
        key=f"del_btn_{db_type}_{table_name}_{selected_id}",
    ):
        if not confirmed:
            st.error(
                "Deletion blocked: please tick the confirmation checkbox above before deleting."
            )
            return

        ok_del, msg_del = delete_employee(db_type, table_name, selected_id, config)
        if ok_del:
            st.session_state["delete_flash"] = (True, msg_del)
            st.rerun()
        else:
            st.error(msg_del)


def main():
    st.set_page_config(
        page_title="HR Workforce CRUD Web App (DB-API)",
        page_icon="🗂️",
        layout="wide",
    )

    st.title("HR Workforce Management (DB-API)")
    db_type, config, table_name, is_connected = render_sidebar()

    st.caption(
        f"Active Database Engine: **{db_type}** | Active Table: **`{table_name or 'None'}`** | "
        "All operations use parameterized DB-API queries with explicit transaction management."
    )

    if "nav_radio" not in st.session_state:
        qp_view = str(st.query_params.get("view", "read")).lower()
        st.session_state["nav_radio"] = VIEW_MAP.get(qp_view, VIEW_MAP["read"])

    selected_view = st.radio(
        "CRUD Navigation",
        list(VIEW_MAP.values()),
        horizontal=True,
        label_visibility="collapsed",
        key="nav_radio",
    )
    st.query_params["view"] = REVERSE_VIEW_MAP[selected_view]
    st.divider()

    if not is_connected:
        st.info(
            f"Unable to connect to **{db_type}** with the current sidebar settings. "
            "Ensure the database service is running and credentials are valid, then click **Test Connection** in the sidebar."
        )
        return

    if selected_view == VIEW_MAP["read"]:
        render_read_view(db_type, table_name, config)
    elif selected_view == VIEW_MAP["create"]:
        render_create_view(db_type, table_name, config)
    elif selected_view == VIEW_MAP["update"]:
        render_update_view(db_type, table_name, config)
    elif selected_view == VIEW_MAP["delete"]:
        render_delete_view(db_type, table_name, config)


if __name__ == "__main__":
    main()

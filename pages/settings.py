"""Settings page."""

import streamlit as st

from components.loading import show_page_header
from components.notifications import show_error, show_info, show_success
from database.connection import test_connection
from database.init_db import init_database
from database.queries import get_all_datasets, get_dataset_stats
from utils.config import (
    APP_TITLE,
    DB_HOST,
    DB_NAME,
    DB_PORT,
    DB_USER,
    MAX_UPLOAD_SIZE_MB,
)


def render() -> None:
    show_page_header("Settings", "Configure application and database preferences.")

    tab_app, tab_db, tab_datasets = st.tabs(["Application", "Database", "Saved Datasets"])

    with tab_app:
        st.subheader("Application Settings")
        st.text_input("App Title", value=APP_TITLE, disabled=True)
        st.number_input("Max Upload Size (MB)", value=MAX_UPLOAD_SIZE_MB, disabled=True)
        st.caption("Environment variables can be changed in the .env file.")

        if st.session_state.get("dataset_name"):
            st.divider()
            st.subheader("Active Session")
            st.write(f"**Dataset:** {st.session_state.dataset_name}")
            st.write(f"**Rows:** {len(st.session_state.raw_df):,}")
            if st.button("Clear Session Data", type="secondary"):
                for key in ("raw_df", "cleaned_df", "dataset_name", "dataset_id",
                            "upload_metadata", "cleaning_report"):
                    st.session_state[key] = None
                show_success("Session data cleared.")
                st.rerun()

    with tab_db:
        st.subheader("PostgreSQL Connection")
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Host", value=DB_HOST, disabled=True)
            st.text_input("Database", value=DB_NAME, disabled=True)
        with col2:
            st.text_input("Port", value=DB_PORT, disabled=True)
            st.text_input("User", value=DB_USER, disabled=True)

        if st.button("Test Connection", use_container_width=True):
            ok, msg = test_connection()
            if ok:
                show_success(msg)
                st.session_state.db_connected = True
            else:
                show_error(msg)
                st.session_state.db_connected = False

        if st.button("Initialize Database Tables", use_container_width=True):
            ok, msg = init_database()
            if ok:
                show_success(msg)
                st.session_state.db_connected = True
            else:
                show_error(msg)

        stats = get_dataset_stats()
        if stats:
            st.divider()
            st.subheader("Database Statistics")
            st.metric("Total Datasets", int(stats.get("total_datasets", 0)))
            st.metric("Total Rows Stored", f"{int(stats.get('total_rows', 0)):,}")
            st.metric("Avg Health Score", f"{stats.get('avg_health_score', 0):.1f}%")

    with tab_datasets:
        st.subheader("Saved Datasets")
        if not st.session_state.get("db_connected"):
            show_info("Connect to PostgreSQL to view saved datasets.")
            return

        datasets = get_all_datasets()
        if datasets:
            st.dataframe(datasets, use_container_width=True, hide_index=True)
        else:
            show_info("No datasets saved yet. Upload a file to persist data.")

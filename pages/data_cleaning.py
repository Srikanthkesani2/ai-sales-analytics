"""Data Cleaning page."""

from io import BytesIO

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components.kpi_card import render_kpi_card
from components.loading import show_page_header, with_spinner
from components.notifications import show_error, show_info, show_success
from database.queries import update_dataset_table
from utils.data_cleaner import (
    auto_clean,
    convert_column_types,
    drop_missing_rows,
    fill_missing_values,
    remove_duplicates,
)
from utils.data_profiler import detect_cleaning_issues, profile_dataframe
from utils.session_state import get_active_dataframe, has_dataset, set_cleaned_dataset


def render() -> None:
    show_page_header(
        "Data Cleaning",
        "Detect and resolve data quality issues automatically or with manual controls.",
    )

    if not has_dataset():
        show_info("No dataset loaded. Please upload a dataset first.")
        return

    df = st.session_state.raw_df
    issues_data = detect_cleaning_issues(df)
    profile = issues_data["profile"]
    issues = issues_data["issues"]

    _render_detection_summary(profile, issues)
    st.divider()
    _render_cleaning_controls(df, profile)
    st.divider()
    _render_comparison()


def _render_detection_summary(profile: dict, issues: list) -> None:
    st.subheader("Auto-Detection Results")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Missing Values", f"{profile['missing_values']:,}")
    with col2:
        render_kpi_card("Duplicate Rows", f"{profile['duplicate_rows']:,}")
    with col3:
        render_kpi_card("Type Issues", str(profile.get("dtype_issues", 0)))
    with col4:
        render_kpi_card("Outliers", f"{profile.get('total_outliers', 0):,}")

    if issues:
        st.markdown("**Detected Issues**")
        for issue in issues[:20]:
            severity = issue.get("severity", "low")
            st.markdown(
                f'<span class="issue-badge issue-{severity}">{severity}</span> '
                f"{issue['message']}",
                unsafe_allow_html=True,
            )
        if len(issues) > 20:
            st.caption(f"... and {len(issues) - 20} more issues")
    else:
        show_success("No data quality issues detected. Your dataset looks clean!")


def _render_cleaning_controls(df: pd.DataFrame, profile: dict) -> None:
    st.subheader("Cleaning Actions")

    tab_auto, tab_manual = st.tabs(["Auto Clean", "Manual Controls"])

    with tab_auto:
        st.markdown("Apply intelligent cleaning based on detected issues.")
        remove_dups = st.checkbox("Remove duplicate rows", value=True)
        convert_dates = st.checkbox("Convert date columns", value=True)
        convert_currency = st.checkbox("Convert currency columns", value=True)
        convert_pct = st.checkbox("Convert percentage columns", value=True)
        fill_strategy = st.selectbox(
            "Missing value strategy",
            options=["mean", "median", "drop", "none"],
            format_func=lambda x: {
                "mean": "Fill with mean/mode",
                "median": "Fill with median/mode",
                "drop": "Drop rows with missing values",
                "none": "Skip missing values",
            }[x],
        )

        if st.button("Run Auto Clean", type="primary", use_container_width=True):
            with with_spinner("Cleaning dataset..."):
                cleaned, report = auto_clean(
                    df,
                    remove_dups=remove_dups,
                    fill_strategy=fill_strategy,
                    convert_dates=convert_dates,
                    convert_currency=convert_currency,
                    convert_percentages=convert_pct,
                )
                set_cleaned_dataset(cleaned, report)

                if st.session_state.get("db_connected") and st.session_state.get("dataset_id"):
                    ok, msg = update_dataset_table(
                        st.session_state.dataset_id, cleaned
                    )
                    if ok:
                        show_success(msg)
                    else:
                        show_info(msg)

                show_success(
                    f"Cleaning complete. {report['rows_removed']} rows removed, "
                    f"{report['missing_resolved']} missing values resolved."
                )
                st.rerun()

    with tab_manual:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Remove Duplicates**")
            if st.button("Remove Duplicates", use_container_width=True):
                cleaned = remove_duplicates(get_active_dataframe())
                _apply_manual_clean(cleaned, "Removed duplicate rows")

        with col2:
            st.markdown("**Drop Missing Rows**")
            missing_cols = [
                c for c, i in profile["column_info"].items() if i["missing"] > 0
            ]
            drop_cols = st.multiselect(
                "Columns (empty = all)",
                options=missing_cols,
                default=[],
            )
            if st.button("Drop Missing", use_container_width=True):
                cleaned = drop_missing_rows(
                    get_active_dataframe(),
                    columns=drop_cols if drop_cols else None,
                )
                _apply_manual_clean(cleaned, "Dropped rows with missing values")

        st.markdown("**Fill Missing Values**")
        fill_cols = st.multiselect(
            "Select columns",
            options=list(df.columns),
            default=missing_cols[:3] if missing_cols else [],
        )
        fill_strat = st.selectbox(
            "Fill strategy",
            ["mean", "median", "value"],
            key="manual_fill_strategy",
        )
        fill_val = st.text_input("Fill value (for 'value' strategy)", value="0")
        if st.button("Fill Missing Values", use_container_width=True):
            if fill_cols:
                cleaned = fill_missing_values(
                    get_active_dataframe(),
                    strategy=fill_strat,
                    columns=fill_cols,
                    fill_value=fill_val if fill_strat == "value" else None,
                )
                _apply_manual_clean(cleaned, f"Filled missing values in {len(fill_cols)} column(s)")
            else:
                show_error("Select at least one column.")

        st.markdown("**Convert Data Types**")
        type_col = st.selectbox("Column", options=list(df.columns))
        target_type = st.selectbox(
            "Target type",
            ["numeric", "datetime", "percentage", "category", "string", "integer"],
        )
        if st.button("Convert Type", use_container_width=True):
            cleaned = convert_column_types(
                get_active_dataframe(),
                {type_col: target_type},
            )
            _apply_manual_clean(cleaned, f"Converted '{type_col}' to {target_type}")

    active = get_active_dataframe()
    if active is not None:
        st.divider()
        buffer = BytesIO()
        ext = "csv"
        active.to_csv(buffer, index=False)
        st.download_button(
            label="Download Cleaned Dataset (CSV)",
            data=buffer.getvalue(),
            file_name=f"cleaned_{st.session_state.dataset_name or 'dataset'}.csv",
            mime="text/csv",
            use_container_width=True,
        )


def _apply_manual_clean(cleaned: pd.DataFrame, action: str) -> None:
    before = profile_dataframe(st.session_state.raw_df)
    after = profile_dataframe(cleaned)
    report = {
        "before": before,
        "after": after,
        "actions": [action],
        "issues_found": 0,
        "rows_removed": before["rows"] - after["rows"],
        "missing_resolved": before["missing_values"] - after["missing_values"],
    }
    set_cleaned_dataset(cleaned, report)

    if st.session_state.get("db_connected") and st.session_state.get("dataset_id"):
        update_dataset_table(st.session_state.dataset_id, cleaned)

    show_success(action)
    st.rerun()


def _render_comparison() -> None:
    report = st.session_state.get("cleaning_report")
    if not report:
        return

    st.subheader("Before / After Comparison")

    before = report["before"]
    after = report["after"]

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_kpi_card("Rows Before", f"{before['rows']:,}")
    with col2:
        render_kpi_card("Rows After", f"{after['rows']:,}", delta_type="positive")
    with col3:
        render_kpi_card(
            "Missing Before",
            f"{before['missing_values']:,}",
        )
    with col4:
        render_kpi_card(
            "Missing After",
            f"{after['missing_values']:,}",
            delta=f"-{report['missing_resolved']:,} resolved",
            delta_type="positive" if report["missing_resolved"] > 0 else "neutral",
        )

    metrics = ["health_score", "duplicate_rows", "missing_values"]
    labels = ["Health Score", "Duplicates", "Missing Values"]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Before",
            x=labels,
            y=[before[m] for m in metrics],
            marker_color="#94a3b8",
        )
    )
    fig.add_trace(
        go.Bar(
            name="After",
            x=labels,
            y=[after[m] for m in metrics],
            marker_color="#6366f1",
        )
    )
    fig.update_layout(
        barmode="group",
        height=350,
        margin=dict(t=30, b=30),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig, use_container_width=True)

    if report.get("actions"):
        st.markdown("**Actions Applied**")
        for action in report["actions"]:
            st.markdown(f"- {action}")

"""Upload Dataset page."""

import streamlit as st

from components.kpi_card import render_health_score, render_kpi_card
from components.loading import show_page_header, with_spinner
from components.notifications import show_error, show_info, show_success
from database.queries import save_dataset
from utils.config import ALLOWED_EXTENSIONS, MAX_UPLOAD_SIZE_MB
from utils.data_loader import load_dataframe
from utils.data_profiler import profile_dataframe
from utils.session_state import set_raw_dataset
from utils.validators import ValidationError, validate_upload


def _format_number(value: int) -> str:
    return f"{value:,}"


def render() -> None:
    show_page_header(
        "Upload Dataset",
        "Import CSV or Excel files to begin your sales analytics workflow.",
    )

    allowed = ", ".join(ext.upper().replace(".", "") for ext in sorted(ALLOWED_EXTENSIONS))
    st.markdown(
        f"""
        <div class="upload-zone">
            <p style="font-size:1.1rem; font-weight:600; margin-bottom:0.5rem;">
                Drag & drop your file here
            </p>
            <p style="color:#64748b; margin:0;">
                Supports {allowed} · Max {MAX_UPLOAD_SIZE_MB} MB
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["csv", "xlsx", "xls"],
        help=f"Maximum file size: {MAX_UPLOAD_SIZE_MB} MB",
        label_visibility="collapsed",
    )

    if uploaded_file is not None:
        _process_upload(uploaded_file)

    if st.session_state.get("raw_df") is not None:
        _show_dataset_preview()


def _process_upload(uploaded_file) -> None:
    filename = uploaded_file.name
    file_bytes = uploaded_file.getvalue()

    try:
        with with_spinner("Validating and loading dataset..."):
            extension = validate_upload(filename, file_bytes)
            df = load_dataframe(file_bytes, filename, extension)
            metadata = profile_dataframe(df)

        dataset_id = None
        if st.session_state.get("db_connected"):
            with with_spinner("Saving to PostgreSQL..."):
                dataset_id, db_msg = save_dataset(
                    df,
                    name=filename.rsplit(".", 1)[0],
                    filename=filename,
                    file_type=extension.lstrip("."),
                    metadata=metadata,
                )
                if dataset_id:
                    show_success(db_msg)
                else:
                    show_info(f"Loaded in memory. {db_msg}")

        set_raw_dataset(df, filename, metadata, dataset_id)
        show_success(f"Successfully loaded '{filename}' — {metadata['rows']:,} rows, {metadata['columns']} columns.")

    except ValidationError as exc:
        show_error(str(exc))
    except Exception as exc:
        show_error(f"Unexpected error: {exc}")


def _show_dataset_preview() -> None:
    df = st.session_state.raw_df
    metadata = st.session_state.upload_metadata or {}

    st.divider()
    st.subheader("Dataset Information")

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        render_kpi_card("Rows", _format_number(metadata.get("rows", len(df))))
    with col2:
        render_kpi_card("Columns", str(metadata.get("columns", len(df.columns))))
    with col3:
        render_kpi_card("Memory", f"{metadata.get('memory_usage_mb', 0)} MB")
    with col4:
        render_kpi_card("Missing", _format_number(metadata.get("missing_values", 0)))
    with col5:
        render_kpi_card("Duplicates", _format_number(metadata.get("duplicate_rows", 0)))

    col_left, col_right = st.columns([1, 2])
    with col_left:
        render_health_score(metadata.get("health_score", 0))

    with col_right:
        st.subheader("Column Summary")
        column_info = metadata.get("column_info", {})
        if column_info:
            summary_rows = []
            for col_name, info in column_info.items():
                tags = ", ".join(info.get("tags", [])) or "—"
                summary_rows.append(
                    {
                        "Column": col_name,
                        "Type": info.get("dtype", ""),
                        "Missing": info.get("missing", 0),
                        "Unique": info.get("unique", 0),
                        "Outliers": info.get("outliers", 0),
                        "Tags": tags,
                    }
                )
            st.dataframe(summary_rows, use_container_width=True, hide_index=True)

    st.subheader("Dataset Preview")
    st.dataframe(df.head(100), use_container_width=True, hide_index=True)

    st.caption(f"Showing first 100 of {len(df):,} rows")

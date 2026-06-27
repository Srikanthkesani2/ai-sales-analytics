"""Centralized Streamlit session state management."""

from typing import Any, Optional

import pandas as pd
import streamlit as st


def init_session_state() -> None:
    defaults: dict[str, Any] = {
        "current_page": "Dashboard",
        "theme": "light",
        "raw_df": None,
        "cleaned_df": None,
        "dataset_name": None,
        "dataset_id": None,
        "upload_metadata": None,
        "cleaning_report": None,
        "db_connected": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def get_active_dataframe() -> Optional[pd.DataFrame]:
    if st.session_state.get("cleaned_df") is not None:
        return st.session_state.cleaned_df
    return st.session_state.get("raw_df")


def set_raw_dataset(
    df: pd.DataFrame,
    name: str,
    metadata: dict,
    dataset_id: Optional[int] = None,
) -> None:
    st.session_state.raw_df = df
    st.session_state.cleaned_df = None
    st.session_state.dataset_name = name
    st.session_state.dataset_id = dataset_id
    st.session_state.upload_metadata = metadata
    st.session_state.cleaning_report = None


def set_cleaned_dataset(df: pd.DataFrame, report: dict) -> None:
    st.session_state.cleaned_df = df
    st.session_state.cleaning_report = report


def has_dataset() -> bool:
    return st.session_state.get("raw_df") is not None

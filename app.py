"""Sales Analytics Dashboard — Phase 1 entry point."""

import streamlit as st

from components.sidebar import render_sidebar
from components.theme import inject_custom_css
from database.connection import test_connection
from database.init_db import init_database
from pages import (
    analytics,
    dashboard,
    data_cleaning,
    placeholders,
    settings,
    upload,
)
from utils.config import APP_TITLE
from utils.session_state import init_session_state

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGE_ROUTES = {
    "Dashboard": dashboard.render,
    "Upload Dataset": upload.render,
    "Data Cleaning": data_cleaning.render,
    "Analytics": analytics.render,
    "AI Assistant": placeholders.render_ai_assistant,
    "Forecast": placeholders.render_forecast,
    "Reports": placeholders.render_reports,
    "Settings": settings.render,
}


def _init_database_silent() -> None:
    if st.session_state.get("_db_initialized"):
        return
    ok, _ = test_connection()
    if ok:
        init_database()
        st.session_state.db_connected = True
    else:
        st.session_state.db_connected = False
    st.session_state._db_initialized = True


def main() -> None:
    init_session_state()
    _init_database_silent()

    theme = st.session_state.get("theme", "light")
    inject_custom_css(theme)

    current_page = render_sidebar()
    render_fn = PAGE_ROUTES.get(current_page, dashboard.render)
    render_fn()


if __name__ == "__main__":
    main()

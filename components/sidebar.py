"""Sidebar navigation component."""

import streamlit as st

from utils.config import APP_TITLE

NAV_ITEMS = [
    ("Dashboard", "📊"),
    ("Upload Dataset", "📤"),
    ("Data Cleaning", "🧹"),
    ("Analytics", "📈"),
    ("AI Assistant", "🤖"),
    ("Forecast", "🔮"),
    ("Reports", "📋"),
    ("Settings", "⚙️"),
]

PHASE_1_PAGES = {"Dashboard", "Upload Dataset", "Data Cleaning", "Settings"}


def render_sidebar() -> str:
    with st.sidebar:
        st.markdown(f"# {APP_TITLE}")
        st.caption("AI-Powered Sales Analytics")
        st.divider()

        current = st.session_state.get("current_page", "Dashboard")
        selected = current

        for page, icon in NAV_ITEMS:
            is_active = page == current
            label = f"{icon}  {page}"
            if st.button(
                label,
                key=f"nav_{page}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                selected = page
                st.session_state.current_page = page

        st.divider()

        theme = st.session_state.get("theme", "light")
        new_theme = st.toggle("Dark Mode", value=(theme == "dark"))
        if new_theme and theme != "dark":
            st.session_state.theme = "dark"
            st.rerun()
        elif not new_theme and theme != "light":
            st.session_state.theme = "light"
            st.rerun()

        st.divider()
        db_status = "🟢 Connected" if st.session_state.get("db_connected") else "🔴 Offline"
        st.caption(f"Database: {db_status}")

        if st.session_state.get("dataset_name"):
            st.caption(f"Active: {st.session_state.dataset_name}")

    return selected

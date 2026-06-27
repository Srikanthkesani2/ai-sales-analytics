"""Placeholder pages for future phases."""

import streamlit as st

from components.loading import show_page_header
from components.notifications import show_info


def _coming_soon(title: str, subtitle: str, phase: str, features: list[str]) -> None:
    show_page_header(title, subtitle)
    features_html = "".join(f"<li>{f}</li>" for f in features)
    st.markdown(
        f"""
        <div class="coming-soon-banner">
            <h3 style="margin-bottom:0.5rem;">Coming in {phase}</h3>
            <ul style="text-align:left; display:inline-block; color:#64748b;">
                {features_html}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_analytics() -> None:
    _coming_soon(
        "Analytics",
        "Deep-dive into sales performance with interactive visualizations.",
        "Phase 2",
        [
            "Revenue trend analysis",
            "Product performance breakdown",
            "Regional sales heatmaps",
            "Custom filter panels",
        ],
    )
    if st.session_state.get("raw_df") is None:
        show_info("Upload and clean a dataset to prepare for analytics.")


def render_ai_assistant() -> None:
    _coming_soon(
        "AI Assistant",
        "Ask natural language questions about your sales data.",
        "Phase 3",
        [
            "Natural language queries",
            "Automated insight generation",
            "Anomaly explanations",
            "Smart recommendations",
        ],
    )


def render_forecast() -> None:
    _coming_soon(
        "Forecast",
        "Predict future sales with machine learning models.",
        "Phase 3",
        [
            "Time-series forecasting",
            "Confidence intervals",
            "Seasonality detection",
            "What-if scenario modeling",
        ],
    )


def render_reports() -> None:
    _coming_soon(
        "Reports",
        "Generate and export professional sales reports.",
        "Phase 3",
        [
            "PDF report generation",
            "Scheduled email reports",
            "Custom report templates",
            "Executive summary dashboards",
        ],
    )

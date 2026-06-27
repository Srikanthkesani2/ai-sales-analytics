"""Reusable KPI card component."""

import streamlit as st


def render_kpi_card(
    label: str,
    value: str,
    delta: str = "",
    delta_type: str = "neutral",
) -> None:
    delta_class = delta_type if delta_type in ("positive", "negative", "neutral") else "neutral"
    delta_html = f'<div class="kpi-delta {delta_class}">{delta}</div>' if delta else ""
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_health_score(score: float) -> None:
    if score >= 80:
        css_class, label = "health-excellent", "Excellent"
    elif score >= 60:
        css_class, label = "health-good", "Good"
    elif score >= 40:
        css_class, label = "health-fair", "Fair"
    else:
        css_class, label = "health-poor", "Poor"

    st.markdown(
        f"""
        <div class="kpi-card" style="text-align:center;">
            <div class="kpi-label">Dataset Health Score</div>
            <div class="health-score {css_class}">{score}%</div>
            <div class="kpi-delta neutral">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

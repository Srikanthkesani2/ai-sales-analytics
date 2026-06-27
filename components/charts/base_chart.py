"""Shared chart configuration and rendering utilities."""

from typing import Optional

import plotly.graph_objects as go
import streamlit as st

CHART_PALETTE = [
    "#4f46e5",
    "#0284c7",
    "#059669",
    "#d97706",
    "#7c3aed",
    "#0891b2",
    "#dc2626",
    "#64748b",
    "#0d9488",
    "#9333ea",
]

SEQUENTIAL_SCALE = [
    [0.0, "#eef2ff"],
    [0.25, "#c7d2fe"],
    [0.5, "#818cf8"],
    [0.75, "#4f46e5"],
    [1.0, "#312e81"],
]


def base_layout(title: str, height: int = 380, theme: str = "light") -> dict:
    bg = "rgba(0,0,0,0)" 
    text = "#0f172a" if theme == "light" else "#f0f2f6"
    grid = "#e2e8f0" if theme == "light" else "#2d3148"
    return dict(
        title=dict(text=title, font=dict(size=14, color=text), x=0.02),
        height=height,
        margin=dict(l=40, r=20, t=50, b=40),
        plot_bgcolor=bg,
        paper_bgcolor=bg,
        font=dict(family="Inter, sans-serif", color=text, size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hovermode="closest",
        xaxis=dict(showgrid=True, gridcolor=grid, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor=grid, zeroline=False),
    )


def render_chart(
    fig: go.Figure,
    key: str,
    enable_selection: bool = False,
) -> Optional[dict]:
    kwargs = dict(use_container_width=True, key=key)
    if enable_selection:
        kwargs["on_select"] = "rerun"
        kwargs["selection_mode"] = "points"
    return st.plotly_chart(fig, **kwargs)


def format_currency(value: float) -> str:
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:.1f}K"
    return f"${value:,.0f}"


def format_number(value: float) -> str:
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"
    return f"{value:,.0f}"

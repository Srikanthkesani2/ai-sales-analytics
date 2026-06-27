"""Trend and time-series chart components."""

import plotly.graph_objects as go
import pandas as pd

from components.charts.base_chart import CHART_PALETTE, base_layout, render_chart


def monthly_sales_trend(df: pd.DataFrame, theme: str = "light", key: str = "monthly_trend") -> None:
    if df.empty:
        return
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["year_month"],
            y=df["revenue"],
            mode="lines+markers",
            name="Revenue",
            line=dict(color=CHART_PALETTE[0], width=2.5),
            marker=dict(size=6),
            fill="tozeroy",
            fillcolor="rgba(79,70,229,0.08)",
            hovertemplate="%{x}<br>Revenue: $%{y:,.0f}<extra></extra>",
        )
    )
    if "profit" in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df["year_month"],
                y=df["profit"],
                mode="lines+markers",
                name="Profit",
                line=dict(color=CHART_PALETTE[2], width=2),
                marker=dict(size=5),
                hovertemplate="%{x}<br>Profit: $%{y:,.0f}<extra></extra>",
            )
        )
    fig.update_layout(**base_layout("Monthly Sales Trend", height=360, theme=theme))
    fig.update_layout(transition={"duration": 400})
    render_chart(fig, key=key)


def yearly_sales_trend(df: pd.DataFrame, theme: str = "light", key: str = "yearly_trend") -> None:
    if df.empty:
        return
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["year"].astype(str),
            y=df["revenue"],
            name="Revenue",
            marker_color=CHART_PALETTE[0],
            hovertemplate="Year %{x}<br>Revenue: $%{y:,.0f}<extra></extra>",
        )
    )
    if "profit" in df.columns:
        fig.add_trace(
            go.Bar(
                x=df["year"].astype(str),
                y=df["profit"],
                name="Profit",
                marker_color=CHART_PALETTE[2],
                hovertemplate="Year %{x}<br>Profit: $%{y:,.0f}<extra></extra>",
            )
        )
    fig.update_layout(**base_layout("Yearly Sales Trend", height=360, theme=theme), barmode="group")
    render_chart(fig, key=key)

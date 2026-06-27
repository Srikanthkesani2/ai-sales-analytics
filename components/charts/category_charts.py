"""Category and ranking chart components."""

from typing import Optional

import plotly.graph_objects as go
import pandas as pd

from components.charts.base_chart import CHART_PALETTE, base_layout, render_chart


def horizontal_bar_chart(
    df: pd.DataFrame,
    field: str,
    title: str,
    theme: str = "light",
    key: str = "hbar",
    top_n: int = 10,
    enable_selection: bool = False,
) -> None:
    if df.empty:
        return
    data = df.head(top_n).sort_values("revenue", ascending=True)
    fig = go.Figure(
        go.Bar(
            x=data["revenue"],
            y=data[field].astype(str),
            orientation="h",
            marker=dict(
                color=data["revenue"],
                colorscale=[[0, "#c7d2fe"], [1, CHART_PALETTE[0]]],
                showscale=False,
            ),
            hovertemplate=f"%{{y}}<br>Revenue: $%{{x:,.0f}}<extra></extra>",
        )
    )
    fig.update_layout(**base_layout(title, height=max(320, top_n * 32), theme=theme))
    render_chart(fig, key=key, enable_selection=enable_selection)


def vertical_bar_chart(
    df: pd.DataFrame,
    field: str,
    title: str,
    theme: str = "light",
    key: str = "vbar",
    enable_selection: bool = False,
) -> Optional[object]:
    if df.empty:
        return None
    fig = go.Figure(
        go.Bar(
            x=df[field].astype(str),
            y=df["revenue"],
            marker_color=CHART_PALETTE[: len(df)],
            hovertemplate=f"%{{x}}<br>Revenue: $%{{y:,.0f}}<extra></extra>",
        )
    )
    fig.update_layout(**base_layout(title, height=360, theme=theme))
    return render_chart(fig, key=key, enable_selection=enable_selection)


def donut_chart(
    df: pd.DataFrame,
    field: str,
    title: str,
    theme: str = "light",
    key: str = "donut",
) -> None:
    if df.empty:
        return
    fig = go.Figure(
        go.Pie(
            labels=df[field].astype(str),
            values=df["revenue"],
            hole=0.55,
            marker=dict(colors=CHART_PALETTE),
            hovertemplate="%{label}<br>$%{value:,.0f} (%{percent})<extra></extra>",
            textinfo="percent",
            textposition="outside",
        )
    )
    layout = base_layout(title, height=360, theme=theme)
    layout["showlegend"] = True
    fig.update_layout(**layout)
    render_chart(fig, key=key)


def grouped_profit_chart(df: pd.DataFrame, theme: str = "light", key: str = "profit_analysis") -> None:
    if df.empty:
        return
    fig = go.Figure()
    fig.add_trace(
        go.Bar(name="Revenue", x=df["category"], y=df["revenue"], marker_color=CHART_PALETTE[0])
    )
    fig.add_trace(
        go.Bar(name="Profit", x=df["category"], y=df["profit"], marker_color=CHART_PALETTE[2])
    )
    fig.add_trace(
        go.Scatter(
            name="Margin %",
            x=df["category"],
            y=df["margin_pct"],
            mode="lines+markers",
            yaxis="y2",
            line=dict(color=CHART_PALETTE[3], width=2),
        )
    )
    layout = base_layout("Profit Analysis by Category", height=380, theme=theme)
    layout["barmode"] = "group"
    layout["yaxis2"] = dict(title="Margin %", overlaying="y", side="right", showgrid=False)
    fig.update_layout(**layout)
    render_chart(fig, key=key)


def payment_distribution(df: pd.DataFrame, theme: str = "light", key: str = "payment") -> None:
    donut_chart(df, "payment_method", "Payment Method Distribution", theme, key)

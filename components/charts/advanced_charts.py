"""Advanced analytical chart components."""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from components.charts.base_chart import CHART_PALETTE, SEQUENTIAL_SCALE, base_layout, render_chart


def sales_heatmap(df: pd.DataFrame, theme: str = "light", key: str = "heatmap") -> None:
    if df.empty:
        return
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    cols = [c for c in month_order if c in df.columns]
    if not cols:
        cols = list(df.columns)
    z = df[cols].values
    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=cols,
            y=df.index.astype(str),
            colorscale=SEQUENTIAL_SCALE,
            hovertemplate="Region: %{y}<br>%{x}: $%{z:,.0f}<extra></extra>",
        )
    )
    fig.update_layout(**base_layout("Sales Heatmap — Region × Month", height=380, theme=theme))
    render_chart(fig, key=key)


def treemap_chart(df: pd.DataFrame, theme: str = "light", key: str = "treemap") -> None:
    if df.empty or "category" not in df.columns:
        return
    path_cols = ["category"]
    if "sub_category" in df.columns:
        path_cols.append("sub_category")
    if "product" in df.columns:
        path_cols.append("product")

    fig = px.treemap(
        df,
        path=path_cols,
        values="revenue",
        color="revenue",
        color_continuous_scale=SEQUENTIAL_SCALE,
        hover_data={"revenue": ":,.0f", "profit": ":,.0f"} if "profit" in df.columns else {"revenue": ":,.0f"},
    )
    fig.update_layout(**base_layout("Revenue Treemap", height=420, theme=theme))
    fig.update_traces(hovertemplate="<b>%{label}</b><br>Revenue: $%{value:,.0f}<extra></extra>")
    render_chart(fig, key=key)


def scatter_plot(df: pd.DataFrame, theme: str = "light", key: str = "scatter") -> None:
    if df.empty or "revenue" not in df.columns:
        return
    plot_df = df.sample(min(500, len(df)), random_state=42) if len(df) > 500 else df
    color_col = "region" if "region" in df.columns else None
    fig = px.scatter(
        plot_df,
        x="revenue",
        y="profit" if "profit" in df.columns else "quantity",
        color=color_col,
        size="quantity" if "quantity" in df.columns else None,
        color_discrete_sequence=CHART_PALETTE,
        opacity=0.75,
        hover_data=["product"] if "product" in df.columns else None,
    )
    y_label = "Profit" if "profit" in df.columns else "Quantity"
    layout = base_layout(f"Revenue vs {y_label}", height=380, theme=theme)
    fig.update_layout(**layout)
    fig.update_traces(hovertemplate="Revenue: $%{x:,.0f}<br>" + y_label + ": %{y:,.0f}<extra></extra>")
    render_chart(fig, key=key)


def correlation_matrix(corr: pd.DataFrame, theme: str = "light", key: str = "correlation") -> None:
    if corr.empty:
        return
    fig = go.Figure(
        go.Heatmap(
            z=corr.values,
            x=corr.columns,
            y=corr.index,
            colorscale=SEQUENTIAL_SCALE,
            zmid=0,
            text=corr.values,
            texttemplate="%{text}",
            hovertemplate="%{x} vs %{y}<br>Correlation: %{z:.2f}<extra></extra>",
        )
    )
    fig.update_layout(**base_layout("Correlation Matrix", height=400, theme=theme))
    render_chart(fig, key=key)

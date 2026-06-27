"""Dashboard KPI row rendering."""

import streamlit as st

from components.charts.base_chart import format_currency, format_number
from components.kpi_card import render_kpi_card


def render_kpi_row(kpis: dict) -> None:
    row1 = st.columns(5)
    cards_row1 = [
        ("Total Revenue", format_currency(kpis["total_revenue"]), "", "neutral"),
        ("Total Profit", format_currency(kpis["total_profit"]), "", "positive"),
        ("Total Orders", format_number(kpis["total_orders"]), "", "neutral"),
        ("Avg Order Value", format_currency(kpis["average_order_value"]), "", "neutral"),
        ("Profit Margin", f"{kpis['profit_margin']:.1f}%", "", "positive" if kpis["profit_margin"] > 0 else "neutral"),
    ]
    for col, (label, value, delta, dtype) in zip(row1, cards_row1):
        with col:
            render_kpi_card(label, value, delta, dtype)

    row2 = st.columns(5)
    cards_row2 = [
        ("Customers", format_number(kpis["customers"]), "", "neutral"),
        ("Products", format_number(kpis["products"]), "", "neutral"),
        ("Top Region", str(kpis["highest_revenue_region"])[:18], "", "neutral"),
        ("Top Product", str(kpis["highest_selling_product"])[:18], "", "positive"),
        ("Lowest Product", str(kpis["lowest_selling_product"])[:18], "", "negative"),
    ]
    for col, (label, value, delta, dtype) in zip(row2, cards_row2):
        with col:
            render_kpi_card(label, value, delta, dtype)

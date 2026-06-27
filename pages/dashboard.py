"""Executive BI Dashboard — Phase 2."""

import streamlit as st

from components.charts import (
    horizontal_bar_chart,
    monthly_sales_trend,
    vertical_bar_chart,
)
from components.filters import apply_cross_filter, render_filter_panel
from components.kpi_dashboard import render_kpi_row
from components.loading import show_page_header
from components.notifications import show_info
from utils.analytics_engine import (
    _df_fingerprint,
    aggregate_by_field,
    aggregate_monthly,
    apply_filters,
    get_kpis,
    get_prepared_dataframe,
    init_filter_state,
    top_n,
)
from utils.session_state import get_active_dataframe, has_dataset


def render() -> None:
    show_page_header(
        "Dashboard",
        "Executive overview of sales performance, revenue, and key business metrics.",
    )

    if not has_dataset():
        show_info("Upload a dataset to view the business intelligence dashboard.")
        return

    raw = get_active_dataframe()
    if raw is None or raw.empty:
        show_info("No data available. Upload a dataset to continue.")
        return

    init_filter_state()
    prepared = get_prepared_dataframe(raw)
    filters = render_filter_panel(prepared, compact=True)
    filtered = apply_filters(
        prepared,
        filters,
        st.session_state.get("cross_filters", {}),
    )

    if filtered.empty:
        show_info("No data matches the current filters. Try resetting filters.")
        return

    fp = _df_fingerprint(filtered)
    kpis = get_kpis(filtered)
    render_kpi_row(kpis)

    st.divider()

    col1, col2 = st.columns(2)
    theme = st.session_state.get("theme", "light")

    with col1:
        monthly = aggregate_monthly(filtered, fp)
        monthly_sales_trend(monthly, theme=theme, key="dash_monthly")

    with col2:
        region_data = aggregate_by_field(filtered, "region", fp)
        event = vertical_bar_chart(
            region_data,
            "region",
            "Region-wise Sales",
            theme=theme,
            key="dash_region",
            enable_selection=True,
        )
        apply_cross_filter("dash_region", event, "region")

    col3, col4 = st.columns(2)
    with col3:
        top_products = top_n(filtered, "product", 10, fp)
        horizontal_bar_chart(
            top_products,
            "product",
            "Top 10 Products",
            theme=theme,
            key="dash_top_products",
        )

    with col4:
        top_customers = top_n(filtered, "customer", 10, fp)
        horizontal_bar_chart(
            top_customers,
            "customer",
            "Top Customers",
            theme=theme,
            key="dash_top_customers",
        )

    st.caption(f"Showing {len(filtered):,} records · Dataset: {st.session_state.dataset_name}")

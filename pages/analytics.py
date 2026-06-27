"""Full Analytics Dashboard — Phase 2."""

import streamlit as st

from components.charts import (
    correlation_matrix,
    donut_chart,
    grouped_profit_chart,
    horizontal_bar_chart,
    monthly_sales_trend,
    payment_distribution,
    sales_heatmap,
    scatter_plot,
    treemap_chart,
    vertical_bar_chart,
    yearly_sales_trend,
)
from components.filters import apply_cross_filter, render_filter_panel
from components.kpi_dashboard import render_kpi_row
from components.loading import show_page_header
from components.notifications import show_info
from utils.analytics_engine import (
    _df_fingerprint,
    aggregate_by_field,
    aggregate_monthly,
    aggregate_yearly,
    apply_filters,
    correlation_matrix as compute_correlation,
    customer_segmentation,
    get_kpis,
    get_prepared_dataframe,
    init_filter_state,
    profit_analysis,
    sales_heatmap_data,
    top_n,
)
from utils.session_state import get_active_dataframe, has_dataset


def render() -> None:
    show_page_header(
        "Analytics",
        "Deep-dive into sales performance with interactive visualizations and cross-filtering.",
    )

    if not has_dataset():
        show_info("Upload a dataset to access the analytics dashboard.")
        return

    raw = get_active_dataframe()
    if raw is None or raw.empty:
        show_info("No data available. Upload a dataset to continue.")
        return

    init_filter_state()
    prepared = get_prepared_dataframe(raw)
    filters = render_filter_panel(prepared, compact=False)
    filtered = apply_filters(
        prepared,
        filters,
        st.session_state.get("cross_filters", {}),
    )

    if filtered.empty:
        show_info("No data matches the current filters. Try resetting filters.")
        return

    fp = _df_fingerprint(filtered)
    theme = st.session_state.get("theme", "light")
    kpis = get_kpis(filtered)
    render_kpi_row(kpis)

    st.divider()

    tab_trends, tab_products, tab_customers, tab_advanced = st.tabs(
        ["Trends & Regions", "Products & Categories", "Customers & Payments", "Advanced Analysis"]
    )

    with tab_trends:
        c1, c2 = st.columns(2)
        with c1:
            monthly_sales_trend(aggregate_monthly(filtered, fp), theme=theme, key="an_monthly")
        with c2:
            yearly_sales_trend(aggregate_yearly(filtered, fp), theme=theme, key="an_yearly")

        c3, c4 = st.columns(2)
        with c3:
            region_data = aggregate_by_field(filtered, "region", fp)
            event = vertical_bar_chart(
                region_data, "region", "Region-wise Sales",
                theme=theme, key="an_region", enable_selection=True,
            )
            apply_cross_filter("an_region", event, "region")
        with c4:
            heatmap = sales_heatmap_data(filtered, fp)
            if not heatmap.empty:
                sales_heatmap(heatmap, theme=theme, key="an_heatmap")

    with tab_products:
        c1, c2 = st.columns(2)
        with c1:
            cat_data = aggregate_by_field(filtered, "category", fp)
            vertical_bar_chart(cat_data, "category", "Category Sales", theme=theme, key="an_category")
        with c2:
            sub_data = aggregate_by_field(filtered, "sub_category", fp)
            horizontal_bar_chart(
                sub_data, "sub_category", "Sub-category Sales",
                theme=theme, key="an_subcategory", top_n=12,
            )

        c3, c4 = st.columns(2)
        with c3:
            top_products = top_n(filtered, "product", 10, fp)
            horizontal_bar_chart(
                top_products, "product", "Top 10 Products",
                theme=theme, key="an_top_products",
            )
        with c4:
            profit_data = profit_analysis(filtered, fp)
            if not profit_data.empty:
                grouped_profit_chart(profit_data, theme=theme, key="an_profit")

        treemap_chart(filtered, theme=theme, key="an_treemap")

    with tab_customers:
        c1, c2 = st.columns(2)
        with c1:
            top_customers = top_n(filtered, "customer", 10, fp)
            horizontal_bar_chart(
                top_customers, "customer", "Top Customers",
                theme=theme, key="an_top_customers",
            )
        with c2:
            seg_data = customer_segmentation(filtered, fp)
            if not seg_data.empty:
                seg_field = next(
                    (c for c in seg_data.columns if c not in ("revenue", "profit", "orders")),
                    None,
                )
                if seg_field:
                    donut_chart(
                        seg_data, seg_field, "Customer Segmentation",
                        theme=theme, key="an_segmentation",
                    )

        c3, c4 = st.columns(2)
        with c3:
            if "payment_method" in filtered.columns:
                pay_data = aggregate_by_field(filtered, "payment_method", fp)
                payment_distribution(pay_data, theme=theme, key="an_payment")
        with c4:
            if "gender" in filtered.columns:
                gender_data = aggregate_by_field(filtered, "gender", fp)
                donut_chart(gender_data, "gender", "Sales by Gender", theme=theme, key="an_gender")

    with tab_advanced:
        c1, c2 = st.columns(2)
        with c1:
            scatter_plot(filtered, theme=theme, key="an_scatter")
        with c2:
            corr = compute_correlation(filtered, fp)
            if not corr.empty:
                correlation_matrix(corr, theme=theme, key="an_corr")

        if "age_group" in filtered.columns:
            age_data = aggregate_by_field(filtered, "age_group", fp)
            vertical_bar_chart(
                age_data, "age_group", "Sales by Age Group",
                theme=theme, key="an_age_group",
            )

    st.caption(
        f"Analytics view · {len(filtered):,} of {len(prepared):,} records · "
        f"Dataset: {st.session_state.dataset_name}"
    )

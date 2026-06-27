"""Interactive filter panel for analytics dashboards."""

import streamlit as st

from utils.analytics_engine import get_filter_options, init_filter_state


def render_filter_panel(df, compact: bool = False) -> dict:
    init_filter_state()
    options = get_filter_options(df)
    filters: dict = {}

    with st.expander("Filters", expanded=not compact):
        reset_col, info_col = st.columns([1, 3])
        with reset_col:
            if st.button("Reset Filters", use_container_width=True, key="reset_filters"):
                st.session_state.analytics_filters = {}
                st.session_state.cross_filters = {}
                st.rerun()
        with info_col:
            active = sum(1 for v in st.session_state.analytics_filters.values() if v)
            if active:
                st.caption(f"{active} filter(s) active · Charts update instantly")

        if "date" in options:
            start, end = options["date"]
            date_range = st.date_input(
                "Date Range",
                value=(start, end),
                min_value=start,
                max_value=end,
                key="filter_date_range",
            )
            if isinstance(date_range, tuple) and len(date_range) == 2:
                filters["date"] = list(date_range)

        if compact:
            cols = st.columns(4)
        else:
            cols = st.columns(4)

        field_groups = [
            ("year", "Year"),
            ("month", "Month"),
            ("quarter", "Quarter"),
            ("region", "Region"),
            ("state", "State"),
            ("city", "City"),
            ("customer", "Customer"),
            ("category", "Category"),
            ("sub_category", "Sub Category"),
            ("product", "Product"),
            ("payment_method", "Payment Method"),
            ("gender", "Gender"),
            ("age_group", "Age Group"),
        ]

        for idx, (field, label) in enumerate(field_groups):
            if field not in options:
                continue
            col = cols[idx % len(cols)]
            with col:
                selected = st.multiselect(
                    label,
                    options=options[field],
                    default=st.session_state.analytics_filters.get(field, []),
                    key=f"filter_{field}",
                )
                if selected:
                    filters[field] = selected

    st.session_state.analytics_filters = filters
    return filters


def apply_cross_filter(chart_key: str, event, field: str) -> None:
    if not event or not hasattr(event, "selection"):
        return
    points = event.selection.get("points", []) if event.selection else []
    if not points:
        return
    values = list({str(p.get("x", p.get("y", p.get("label", "")))) for p in points})
    values = [v for v in values if v]
    if values:
        st.session_state.cross_filters[field] = values
        st.caption(f"Cross-filter active on {field}: {', '.join(values[:3])}{'…' if len(values) > 3 else ''}")

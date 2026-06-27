"""Analytics computation engine with caching and filtering."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Optional

import pandas as pd
import streamlit as st

from utils.column_mapper import normalize_dataframe

FILTER_FIELDS = [
    "date",
    "year",
    "month",
    "quarter",
    "region",
    "state",
    "city",
    "customer",
    "category",
    "sub_category",
    "product",
    "payment_method",
    "gender",
    "age_group",
]


def _df_fingerprint(df: pd.DataFrame) -> str:
    payload = f"{df.shape}|{list(df.columns)}|{len(df)}"
    return hashlib.md5(payload.encode()).hexdigest()


@st.cache_data(show_spinner=False)
def prepare_analytics_data(df_json: str, fingerprint: str) -> pd.DataFrame:
    df = pd.read_json(df_json)
    normalized, _ = normalize_dataframe(df)
    return normalized


def get_prepared_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    fingerprint = _df_fingerprint(df)
    return prepare_analytics_data(df.to_json(), fingerprint)


def init_filter_state() -> None:
    if "analytics_filters" not in st.session_state:
        st.session_state.analytics_filters = {}
    if "cross_filters" not in st.session_state:
        st.session_state.cross_filters = {}


def get_filter_options(df: pd.DataFrame) -> dict[str, list]:
    options: dict[str, list] = {}
    if "date" in df.columns and df["date"].notna().any():
        min_d, max_d = df["date"].min(), df["date"].max()
        options["date"] = [min_d.date() if hasattr(min_d, "date") else min_d, max_d.date() if hasattr(max_d, "date") else max_d]

    for field in FILTER_FIELDS:
        if field == "date":
            continue
        col = field if field in df.columns else None
        if field == "month" and "month" in df.columns:
            options["month"] = sorted(df["month"].dropna().unique().tolist())
        elif col and col in df.columns:
            values = df[col].dropna().unique().tolist()
            options[field] = sorted([str(v) for v in values])
    return options


def apply_filters(
    df: pd.DataFrame,
    filters: dict[str, Any],
    cross_filters: Optional[dict[str, Any]] = None,
) -> pd.DataFrame:
    result = df.copy()
    cross_filters = cross_filters or {}

    merged = {**filters, **cross_filters}

    if "date" in merged and merged["date"] and "date" in result.columns:
        start, end = merged["date"]
        if start and end:
            result = result[(result["date"] >= pd.Timestamp(start)) & (result["date"] <= pd.Timestamp(end))]

    for field in FILTER_FIELDS:
        if field == "date":
            continue
        selected = merged.get(field)
        if selected and field in result.columns:
            if isinstance(selected, list) and selected:
                result = result[result[field].astype(str).isin([str(s) for s in selected])]

    return result


@st.cache_data(show_spinner=False)
def compute_kpis(df: pd.DataFrame, fingerprint: str) -> dict[str, Any]:
    if df.empty:
        return _empty_kpis()

    revenue = df["revenue"].sum() if "revenue" in df.columns else 0
    profit = df["profit"].sum() if "profit" in df.columns else 0
    orders = df["order_id"].nunique() if "order_id" in df.columns else len(df)
    customers = df["customer"].nunique() if "customer" in df.columns else 0
    products = df["product"].nunique() if "product" in df.columns else 0
    aov = revenue / orders if orders else 0
    margin = (profit / revenue * 100) if revenue else 0

    top_region = "—"
    if "region" in df.columns and "revenue" in df.columns:
        region_sales = df.groupby("region")["revenue"].sum()
        if not region_sales.empty:
            top_region = region_sales.idxmax()

    top_product = "—"
    bottom_product = "—"
    if "product" in df.columns and "revenue" in df.columns:
        product_sales = df.groupby("product")["revenue"].sum()
        if not product_sales.empty:
            top_product = product_sales.idxmax()
            bottom_product = product_sales.idxmin()

    return {
        "total_revenue": revenue,
        "total_profit": profit,
        "total_orders": orders,
        "average_order_value": aov,
        "profit_margin": margin,
        "customers": customers,
        "products": products,
        "highest_revenue_region": top_region,
        "highest_selling_product": top_product,
        "lowest_selling_product": bottom_product,
    }


def _empty_kpis() -> dict[str, Any]:
    return {
        "total_revenue": 0,
        "total_profit": 0,
        "total_orders": 0,
        "average_order_value": 0,
        "profit_margin": 0,
        "customers": 0,
        "products": 0,
        "highest_revenue_region": "—",
        "highest_selling_product": "—",
        "lowest_selling_product": "—",
    }


def get_kpis(df: pd.DataFrame) -> dict[str, Any]:
    return compute_kpis(df, _df_fingerprint(df))


@st.cache_data(show_spinner=False)
def aggregate_monthly(df: pd.DataFrame, fingerprint: str) -> pd.DataFrame:
    if "year_month" not in df.columns or "revenue" not in df.columns:
        return pd.DataFrame()
    return (
        df.groupby("year_month", as_index=False)
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"))
        .sort_values("year_month")
    )


@st.cache_data(show_spinner=False)
def aggregate_yearly(df: pd.DataFrame, fingerprint: str) -> pd.DataFrame:
    if "year" not in df.columns or "revenue" not in df.columns:
        return pd.DataFrame()
    return (
        df.groupby("year", as_index=False)
        .agg(revenue=("revenue", "sum"), profit=("profit", "sum"), orders=("order_id", "nunique"))
        .sort_values("year")
    )


@st.cache_data(show_spinner=False)
def aggregate_by_field(df: pd.DataFrame, field: str, fingerprint: str) -> pd.DataFrame:
    if field not in df.columns or "revenue" not in df.columns:
        return pd.DataFrame()
    agg = df.groupby(field, as_index=False).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
    )
    return agg.sort_values("revenue", ascending=False)


@st.cache_data(show_spinner=False)
def top_n(df: pd.DataFrame, field: str, n: int, fingerprint: str) -> pd.DataFrame:
    agg = aggregate_by_field(df, field, fingerprint)
    return agg.head(n) if not agg.empty else agg


@st.cache_data(show_spinner=False)
def customer_segmentation(df: pd.DataFrame, fingerprint: str) -> pd.DataFrame:
    if "customer_type" in df.columns:
        return aggregate_by_field(df, "customer_type", fingerprint)
    if "age_group" in df.columns:
        return aggregate_by_field(df, "age_group", fingerprint)
    if "gender" in df.columns:
        return aggregate_by_field(df, "gender", fingerprint)
    return pd.DataFrame()


@st.cache_data(show_spinner=False)
def profit_analysis(df: pd.DataFrame, fingerprint: str) -> pd.DataFrame:
    if "category" not in df.columns:
        return pd.DataFrame()
    agg = df.groupby("category", as_index=False).agg(
        revenue=("revenue", "sum"),
        profit=("profit", "sum"),
    )
    if "cost" in df.columns:
        cost_agg = df.groupby("category", as_index=False).agg(cost=("cost", "sum"))
        agg = agg.merge(cost_agg, on="category")
    else:
        agg["cost"] = agg["revenue"] - agg["profit"]
    agg["margin_pct"] = (agg["profit"] / agg["revenue"] * 100).round(1)
    return agg.sort_values("profit", ascending=False)


@st.cache_data(show_spinner=False)
def sales_heatmap_data(df: pd.DataFrame, fingerprint: str) -> pd.DataFrame:
    if not {"region", "month_name", "revenue"}.issubset(df.columns):
        return pd.DataFrame()
    return (
        df.groupby(["region", "month_name"], as_index=False)["revenue"]
        .sum()
        .pivot(index="region", columns="month_name", values="revenue")
        .fillna(0)
    )


@st.cache_data(show_spinner=False)
def correlation_matrix(df: pd.DataFrame, fingerprint: str) -> pd.DataFrame:
    numeric = df.select_dtypes(include="number")
    cols = [c for c in ["revenue", "profit", "quantity", "cost"] if c in numeric.columns]
    if len(cols) < 2:
        cols = numeric.columns.tolist()[:6]
    if len(cols) < 2:
        return pd.DataFrame()
    return numeric[cols].corr().round(2)


def filters_to_key(filters: dict, cross: dict) -> str:
    return hashlib.md5(json.dumps({"f": filters, "c": cross}, default=str).encode()).hexdigest()

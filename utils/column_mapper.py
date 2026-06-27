"""Semantic column detection and normalization for analytics."""

import re
from typing import Optional

import pandas as pd

FIELD_ALIASES: dict[str, list[str]] = {
    "date": ["date", "order_date", "sale_date", "transaction_date", "created_at", "timestamp"],
    "revenue": ["revenue", "sales_amount", "total_sales", "amount", "sales", "total_amount", "sale_amount"],
    "profit": ["profit", "net_profit", "gross_profit", "margin_amount", "total_profit"],
    "cost": ["cost", "cogs", "unit_cost", "total_cost"],
    "order_id": ["order_id", "order", "transaction_id", "invoice_id", "order_number"],
    "customer": ["customer", "customer_name", "customer_id", "client", "buyer", "client_name"],
    "product": ["product", "product_name", "item", "sku", "item_name"],
    "region": ["region", "territory", "zone", "sales_region"],
    "state": ["state", "province", "state_name"],
    "city": ["city", "town", "city_name"],
    "category": ["category", "product_category", "cat", "main_category"],
    "sub_category": ["sub_category", "subcategory", "sub_cat", "product_subcategory", "subcategory_name"],
    "payment_method": ["payment_method", "payment", "payment_type", "pay_method", "payment_mode"],
    "gender": ["gender", "sex", "customer_gender"],
    "age": ["age", "customer_age"],
    "age_group": ["age_group", "age_range", "age_bucket", "customer_age_group"],
    "quantity": ["quantity", "units_sold", "units", "qty", "order_quantity"],
    "customer_type": ["customer_type", "segment", "customer_segment", "client_type"],
}


def _normalize_name(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "_", str(name).lower()).strip("_")


def detect_column(df: pd.DataFrame, field: str) -> Optional[str]:
    aliases = {_normalize_name(a) for a in FIELD_ALIASES.get(field, [])}
    for col in df.columns:
        if _normalize_name(col) in aliases:
            return col
    return None


def detect_mapping(df: pd.DataFrame) -> dict[str, Optional[str]]:
    return {field: detect_column(df, field) for field in FIELD_ALIASES}


def _parse_numeric(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return series
    cleaned = (
        series.astype(str)
        .str.replace(r"[\$€£¥,]", "", regex=True)
        .str.replace("%", "", regex=False)
        .str.strip()
    )
    return pd.to_numeric(cleaned, errors="coerce")


def normalize_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Optional[str]]]:
    mapping = detect_mapping(df)
    result = df.copy()

    for field, col in mapping.items():
        if col and col in result.columns and col != field:
            result[field] = result[col]

    if "revenue" in result.columns:
        result["revenue"] = _parse_numeric(result["revenue"])

    if "profit" in result.columns:
        result["profit"] = _parse_numeric(result["profit"])
    elif "cost" in result.columns and "revenue" in result.columns:
        result["cost"] = _parse_numeric(result["cost"])
        result["profit"] = result["revenue"] - result["cost"]
    elif "revenue" in result.columns:
        result["profit"] = result["revenue"] * 0.28

    if "cost" in result.columns and "cost" not in mapping:
        result["cost"] = _parse_numeric(result["cost"])

    if "quantity" in result.columns:
        result["quantity"] = _parse_numeric(result["quantity"]).fillna(1)
    elif "revenue" in result.columns:
        result["quantity"] = 1

    if "date" in result.columns:
        result["date"] = pd.to_datetime(result["date"], errors="coerce")
        result["year"] = result["date"].dt.year
        result["month"] = result["date"].dt.month
        result["month_name"] = result["date"].dt.strftime("%b")
        result["quarter"] = result["date"].dt.quarter
        result["year_month"] = result["date"].dt.to_period("M").astype(str)

    if "customer" not in result.columns and "customer_type" in result.columns:
        result["customer"] = result["customer_type"].astype(str) + "_" + (result.index % 100).astype(str)

    if "order_id" not in result.columns:
        result["order_id"] = result.index.astype(str)

    if "age" in result.columns and "age_group" not in result.columns:
        ages = _parse_numeric(result["age"])
        result["age_group"] = pd.cut(
            ages,
            bins=[0, 25, 35, 45, 55, 100],
            labels=["18-25", "26-35", "36-45", "46-55", "55+"],
            right=True,
        ).astype(str)

    if "category" not in result.columns and "product" in result.columns:
        result["category"] = result["product"].astype(str).str.split().str[0]

    if "sub_category" not in result.columns and "product" in result.columns:
        result["sub_category"] = result["product"]

    if "payment_method" not in result.columns:
        result["payment_method"] = "Unknown"

    if "gender" not in result.columns:
        result["gender"] = "Unknown"

    if "state" not in result.columns and "region" in result.columns:
        result["state"] = result["region"]

    if "city" not in result.columns and "region" in result.columns:
        result["city"] = result["region"]

    return result, mapping

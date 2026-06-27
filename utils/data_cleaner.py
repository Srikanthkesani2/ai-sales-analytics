"""Data cleaning operations with before/after tracking."""

from typing import Any, Optional

import numpy as np
import pandas as pd

from utils.data_profiler import detect_cleaning_issues, profile_dataframe


def _strip_currency(value: Any) -> Any:
    if pd.isna(value):
        return value
    text = str(value).strip()
    for symbol in ("$", "€", "£", "¥", ","):
        text = text.replace(symbol, "")
    try:
        return float(text)
    except ValueError:
        return value


def _strip_percentage(value: Any) -> Any:
    if pd.isna(value):
        return value
    text = str(value).strip().replace("%", "")
    try:
        return float(text) / 100
    except ValueError:
        return value


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates().reset_index(drop=True)


def drop_missing_rows(df: pd.DataFrame, columns: Optional[list[str]] = None) -> pd.DataFrame:
    if columns:
        return df.dropna(subset=columns).reset_index(drop=True)
    return df.dropna().reset_index(drop=True)


def fill_missing_values(
    df: pd.DataFrame,
    strategy: str = "mean",
    columns: Optional[list[str]] = None,
    fill_value: Any = None,
) -> pd.DataFrame:
    result = df.copy()
    target_cols = columns or list(result.columns)

    for col in target_cols:
        if col not in result.columns:
            continue
        series = result[col]
        if not series.isna().any():
            continue

        if strategy == "drop":
            continue
        elif strategy == "value" and fill_value is not None:
            result[col] = series.fillna(fill_value)
        elif pd.api.types.is_numeric_dtype(series):
            if strategy == "median":
                result[col] = series.fillna(series.median())
            else:
                result[col] = series.fillna(series.mean())
        else:
            mode = series.mode()
            result[col] = series.fillna(mode.iloc[0] if not mode.empty else "Unknown")

    return result


def convert_column_types(
    df: pd.DataFrame,
    conversions: dict[str, str],
) -> pd.DataFrame:
    result = df.copy()
    for col, target in conversions.items():
        if col not in result.columns:
            continue
        try:
            if target == "datetime":
                result[col] = pd.to_datetime(result[col], errors="coerce")
            elif target == "numeric":
                if result[col].dtype == object:
                    result[col] = result[col].apply(_strip_currency)
                result[col] = pd.to_numeric(result[col], errors="coerce")
            elif target == "percentage":
                result[col] = result[col].apply(_strip_percentage)
            elif target == "category":
                result[col] = result[col].astype("category")
            elif target == "string":
                result[col] = result[col].astype(str)
            elif target == "integer":
                result[col] = pd.to_numeric(result[col], errors="coerce").astype("Int64")
        except (ValueError, TypeError):
            continue
    return result


def auto_clean(
    df: pd.DataFrame,
    remove_dups: bool = True,
    fill_strategy: str = "mean",
    convert_dates: bool = True,
    convert_currency: bool = True,
    convert_percentages: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    before = profile_dataframe(df)
    issues = detect_cleaning_issues(df)
    result = df.copy()
    actions: list[str] = []

    conversions: dict[str, str] = {}
    for col, info in before["column_info"].items():
        tags = info.get("tags", [])
        if convert_dates and "date" in tags and info["dtype"] == "object":
            conversions[col] = "datetime"
        if convert_currency and "currency" in tags:
            conversions[col] = "numeric"
        if convert_percentages and "percentage" in tags:
            conversions[col] = "percentage"

    if conversions:
        result = convert_column_types(result, conversions)
        actions.append(f"Converted types for {len(conversions)} column(s)")

    if remove_dups and before["duplicate_rows"] > 0:
        result = remove_duplicates(result)
        actions.append(f"Removed {before['duplicate_rows']} duplicate row(s)")

    missing_cols = [c for c, i in before["column_info"].items() if i["missing"] > 0]
    if missing_cols and fill_strategy != "none":
        if fill_strategy == "drop":
            result = drop_missing_rows(result, missing_cols)
            actions.append("Dropped rows with missing values")
        else:
            result = fill_missing_values(result, strategy=fill_strategy, columns=missing_cols)
            actions.append(f"Filled missing values using '{fill_strategy}' strategy")

    after = profile_dataframe(result)
    report = {
        "before": before,
        "after": after,
        "actions": actions,
        "issues_found": len(issues["issues"]),
        "rows_removed": before["rows"] - after["rows"],
        "missing_resolved": before["missing_values"] - after["missing_values"],
    }
    return result, report

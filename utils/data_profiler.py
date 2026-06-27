"""Dataset profiling and health scoring."""

import re
from typing import Any

import numpy as np
import pandas as pd


CURRENCY_PATTERN = re.compile(r"^[\$€£¥]\s?[\d,]+\.?\d*$|^\d[\d,]*\.?\d*\s?[\$€£¥]$")
PERCENTAGE_PATTERN = re.compile(r"^\d+\.?\d*\s?%$")
DATE_KEYWORDS = {"date", "time", "timestamp", "created", "updated", "year", "month", "day"}


def _detect_column_types(series: pd.Series, col_name: str) -> list[str]:
    tags: list[str] = []
    name_lower = col_name.lower()

    if any(kw in name_lower for kw in DATE_KEYWORDS):
        tags.append("date_candidate")

    sample = series.dropna().astype(str).head(100)
    if len(sample) == 0:
        return tags

    currency_hits = sample.str.match(CURRENCY_PATTERN).sum()
    if currency_hits / len(sample) > 0.5:
        tags.append("currency")

    pct_hits = sample.str.match(PERCENTAGE_PATTERN).sum()
    if pct_hits / len(sample) > 0.5:
        tags.append("percentage")

    if pd.api.types.is_datetime64_any_dtype(series):
        tags.append("date")
    elif any(kw in name_lower for kw in DATE_KEYWORDS):
        parsed = pd.to_datetime(sample, errors="coerce")
        if parsed.notna().sum() / len(sample) > 0.7:
            tags.append("date")

    return tags


def _detect_outliers(series: pd.Series) -> int:
    if not pd.api.types.is_numeric_dtype(series):
        return 0
    clean = series.dropna()
    if len(clean) < 4:
        return 0
    q1, q3 = clean.quantile(0.25), clean.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return 0
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return int(((clean < lower) | (clean > upper)).sum())


def compute_health_score(
    missing_pct: float,
    duplicate_pct: float,
    dtype_issue_pct: float,
    outlier_pct: float,
) -> float:
    score = 100.0
    score -= min(missing_pct * 0.5, 30)
    score -= min(duplicate_pct * 0.8, 20)
    score -= min(dtype_issue_pct * 0.4, 25)
    score -= min(outlier_pct * 0.2, 15)
    return round(max(score, 0), 1)


def profile_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    rows, cols = df.shape
    missing_total = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    memory_mb = round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)

    column_info: dict[str, dict] = {}
    total_outliers = 0
    dtype_issues = 0

    for col in df.columns:
        series = df[col]
        missing = int(series.isna().sum())
        outliers = _detect_outliers(series)
        total_outliers += outliers
        tags = _detect_column_types(series, col)

        inferred = str(series.dtype)
        if "object" in inferred and "date" in tags:
            dtype_issues += 1

        column_info[col] = {
            "dtype": inferred,
            "missing": missing,
            "missing_pct": round(missing / rows * 100, 2) if rows else 0,
            "unique": int(series.nunique(dropna=True)),
            "outliers": outliers,
            "tags": tags,
        }

    missing_pct = (missing_total / (rows * cols) * 100) if rows * cols else 0
    duplicate_pct = (duplicate_rows / rows * 100) if rows else 0
    dtype_issue_pct = (dtype_issues / cols * 100) if cols else 0
    outlier_pct = (total_outliers / rows * 100) if rows else 0

    health_score = compute_health_score(
        missing_pct, duplicate_pct, dtype_issue_pct, outlier_pct
    )

    return {
        "rows": rows,
        "columns": cols,
        "memory_usage_mb": memory_mb,
        "missing_values": missing_total,
        "duplicate_rows": duplicate_rows,
        "health_score": health_score,
        "column_info": column_info,
        "total_outliers": total_outliers,
        "dtype_issues": dtype_issues,
    }


def detect_cleaning_issues(df: pd.DataFrame) -> dict[str, Any]:
    profile = profile_dataframe(df)
    issues: list[dict] = []

    if profile["duplicate_rows"] > 0:
        issues.append(
            {
                "type": "duplicates",
                "severity": "medium",
                "count": profile["duplicate_rows"],
                "message": f"{profile['duplicate_rows']} duplicate rows detected",
            }
        )

    for col, info in profile["column_info"].items():
        if info["missing"] > 0:
            issues.append(
                {
                    "type": "missing",
                    "severity": "high" if info["missing_pct"] > 20 else "medium",
                    "column": col,
                    "count": info["missing"],
                    "message": f"Column '{col}' has {info['missing']} missing values",
                }
            )
        if info["outliers"] > 0:
            issues.append(
                {
                    "type": "outliers",
                    "severity": "low",
                    "column": col,
                    "count": info["outliers"],
                    "message": f"Column '{col}' has {info['outliers']} potential outliers",
                }
            )
        if "date" in info["tags"] and info["dtype"] == "object":
            issues.append(
                {
                    "type": "dtype",
                    "severity": "medium",
                    "column": col,
                    "message": f"Column '{col}' appears to be a date but stored as text",
                }
            )
        if "currency" in info["tags"]:
            issues.append(
                {
                    "type": "currency",
                    "severity": "low",
                    "column": col,
                    "message": f"Column '{col}' contains currency-formatted values",
                }
            )
        if "percentage" in info["tags"]:
            issues.append(
                {
                    "type": "percentage",
                    "severity": "low",
                    "column": col,
                    "message": f"Column '{col}' contains percentage-formatted values",
                }
            )

    return {"profile": profile, "issues": issues}

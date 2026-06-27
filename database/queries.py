"""Reusable SQL queries for dataset persistence."""

import json
from typing import Optional

import pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from database.connection import get_engine
from database.models import Dataset


def save_dataset(
    df: pd.DataFrame,
    name: str,
    filename: str,
    file_type: str,
    metadata: dict,
) -> tuple[Optional[int], str]:
    engine = get_engine()
    table_name = None

    try:
        with Session(engine) as session:
            record = Dataset(
                name=name,
                filename=filename,
                file_type=file_type,
                row_count=metadata.get("rows", len(df)),
                column_count=metadata.get("columns", len(df.columns)),
                memory_usage_mb=metadata.get("memory_usage_mb", 0),
                missing_values=metadata.get("missing_values", 0),
                duplicate_rows=metadata.get("duplicate_rows", 0),
                health_score=metadata.get("health_score", 0),
                columns_metadata=json.dumps(metadata.get("column_info", {})),
                status="uploaded",
            )
            session.add(record)
            session.flush()
            dataset_id = record.id
            table_name = f"dataset_{dataset_id}"
            record.table_name = table_name
            session.commit()

        df.to_sql(table_name, engine, if_exists="replace", index=False)
        return dataset_id, "Dataset saved to PostgreSQL."

    except SQLAlchemyError as exc:
        return None, f"Failed to save dataset: {exc}"


def update_dataset_table(dataset_id: int, df: pd.DataFrame) -> tuple[bool, str]:
    engine = get_engine()
    table_name = f"dataset_{dataset_id}"
    try:
        df.to_sql(table_name, engine, if_exists="replace", index=False)
        with Session(engine) as session:
            record = session.get(Dataset, dataset_id)
            if record:
                record.status = "cleaned"
                record.row_count = len(df)
                record.column_count = len(df.columns)
                session.commit()
        return True, "Cleaned dataset updated in PostgreSQL."
    except SQLAlchemyError as exc:
        return False, f"Failed to update dataset: {exc}"


def load_dataset(dataset_id: int) -> Optional[pd.DataFrame]:
    engine = get_engine()
    table_name = f"dataset_{dataset_id}"
    try:
        return pd.read_sql_table(table_name, engine)
    except (SQLAlchemyError, ValueError):
        return None


def get_all_datasets() -> list[dict]:
    engine = get_engine()
    try:
        with Session(engine) as session:
            records = session.query(Dataset).order_by(Dataset.created_at.desc()).all()
            return [r.to_dict() for r in records]
    except SQLAlchemyError:
        return []


def get_dataset_stats() -> dict:
    engine = get_engine()
    query = text(
        """
        SELECT
            COUNT(*) AS total_datasets,
            COALESCE(SUM(row_count), 0) AS total_rows,
            COALESCE(AVG(health_score), 0) AS avg_health_score
        FROM datasets
        """
    )
    try:
        with engine.connect() as conn:
            row = conn.execute(query).mappings().first()
            return dict(row) if row else {}
    except SQLAlchemyError:
        return {}

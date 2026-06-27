"""Dataset loading utilities for CSV and Excel files."""

from io import BytesIO

import pandas as pd

from utils.validators import ValidationError


def load_dataframe(file_bytes: bytes, filename: str, extension: str) -> pd.DataFrame:
    try:
        if extension == ".csv":
            for encoding in ("utf-8", "latin-1", "cp1252"):
                try:
                    df = pd.read_csv(BytesIO(file_bytes), encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue
            else:
                raise ValidationError("Unable to decode CSV file. Try UTF-8 encoding.")
        elif extension in {".xlsx", ".xls"}:
            df = pd.read_excel(BytesIO(file_bytes), engine="openpyxl")
        else:
            raise ValidationError(f"Unsupported extension: {extension}")

        if df.empty:
            raise ValidationError("Dataset contains no rows.")

        df.columns = [str(col).strip() for col in df.columns]
        return df

    except ValidationError:
        raise
    except Exception as exc:
        raise ValidationError(f"Failed to parse file: {exc}") from exc

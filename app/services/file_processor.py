import io
from decimal import Decimal, InvalidOperation
from typing import Dict, List, Optional

import pandas as pd
from fastapi import UploadFile

from app.services.categorization_service import categorize_transaction


class FileValidationError(Exception):
    pass


class TransactionFileProcessor:
    REQUIRED_COLUMNS = {
        "date": ["date", "transaction_date", "trans_date"],
        "description": ["description", "desc", "merchant", "payee"],
        "amount": ["amount", "value", "transaction_amount"],
        "type": ["type", "transaction_type", "debit_credit"],
    }

    OPTIONAL_COLUMNS = {"category": ["category", "cat", "transaction_category"]}

    ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
    MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
    MAX_ROWS = 1000  # Maximum transactions per file

    def __init__(self):
        self.validation_errors = []
        self.processed_count = 0

    def validate_file(self, file: UploadFile) -> None:
        if not file.filename or not any(
            file.filename.lower().endswith(ext) for ext in self.ALLOWED_EXTENSIONS
        ):
            raise FileValidationError(
                f"Invalid file type. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"
            )

        if file.size and file.size > self.MAX_FILE_SIZE:
            raise FileValidationError(
                f"File too large. Maximum size: {self.MAX_FILE_SIZE // (1024*1024)}MB"
            )

    def read_file_to_dataframe(self, file: UploadFile) -> pd.DataFrame:
        try:
            content = file.file.read()
            file.file.seek(0)  # Reset file pointer

            if file.filename and file.filename.lower().endswith(".csv"):
                for encoding in ["utf-8", "latin-1", "cp1252"]:
                    try:
                        df = pd.read_csv(io.StringIO(content.decode(encoding)))
                        break
                    except UnicodeDecodeError:
                        continue
                else:
                    raise FileValidationError("Unable to decode CSV file")
            else:
                # Excel file
                df = pd.read_excel(io.BytesIO(content))

            if df.empty:
                raise FileValidationError("File is empty")

            if len(df) > self.MAX_ROWS:
                raise FileValidationError(
                    f"Too many rows. Maximum: {self.MAX_ROWS}, found: {len(df)}"
                )

            return df

        except Exception as e:
            if isinstance(e, FileValidationError):
                raise
            raise FileValidationError(f"Error reading file: {str(e)}")

    def validate_columns(self, df: pd.DataFrame) -> Dict[str, str]:
        df_columns = [col.lower().strip() for col in df.columns]
        column_mapping = {}

        for required_field, possible_names in self.REQUIRED_COLUMNS.items():
            found = False
            for possible_name in possible_names:
                if possible_name.lower() in df_columns:
                    actual_col = df.columns[df_columns.index(possible_name.lower())]
                    column_mapping[required_field] = actual_col
                    found = True
                    break

            if not found:
                raise FileValidationError(
                    f"Required column '{required_field}' not found. "
                    f"Expected one of: {', '.join(possible_names)}"
                )

        for optional_field, possible_names in self.OPTIONAL_COLUMNS.items():
            for possible_name in possible_names:
                if possible_name.lower() in df_columns:
                    actual_col = df.columns[df_columns.index(possible_name.lower())]
                    column_mapping[optional_field] = actual_col
                    break

        return column_mapping

    def validate_data(
        self, df: pd.DataFrame, column_mapping: Dict[str, str]
    ) -> List[Dict]:
        valid_transactions = []
        self.validation_errors = []

        for index, row in df.iterrows():
            try:
                transaction = self._validate_row(row, column_mapping, index + 1)
                if transaction:
                    valid_transactions.append(transaction)
            except Exception as e:
                self.validation_errors.append(f"Row {index + 1}: {str(e)}")

        if not valid_transactions:
            raise FileValidationError(
                f"No valid transactions found. Errors: {'; '.join(self.validation_errors[:5])}"
            )

        return valid_transactions

    def _validate_row(
        self, row: pd.Series, column_mapping: Dict[str, str], row_num: int
    ) -> Optional[Dict]:
        # Skip empty rows
        if row.isna().all():
            return None

        transaction = {}

        date_col = column_mapping["date"]
        try:
            if pd.isna(row[date_col]):
                raise ValueError("Date is required")

            if isinstance(row[date_col], str):
                date_value = pd.to_datetime(row[date_col]).date()
            else:
                date_value = pd.to_datetime(row[date_col]).date()

            transaction["date"] = date_value
        except Exception:
            raise ValueError(f"Invalid date format: {row[date_col]}")

        desc_col = column_mapping["description"]
        description = str(row[desc_col]).strip() if not pd.isna(row[desc_col]) else ""
        if not description:
            raise ValueError("Description is required")
        transaction["description"] = description

        amount_col = column_mapping["amount"]
        try:
            if pd.isna(row[amount_col]):
                raise ValueError("Amount is required")

            amount_value = float(row[amount_col])
            if amount_value == 0:
                raise ValueError("Amount cannot be zero")

            transaction["amount"] = Decimal(str(round(amount_value, 2)))
        except (ValueError, InvalidOperation):
            raise ValueError(f"Invalid amount: {row[amount_col]}")

        type_col = column_mapping["type"]
        if type_col in row.index and not pd.isna(row[type_col]):
            trans_type = str(row[type_col]).lower().strip()
            if trans_type in ["income", "credit", "deposit", "+"]:
                transaction["type"] = "income"
            elif trans_type in ["expense", "debit", "withdrawal", "-"]:
                transaction["type"] = "expense"
            else:
                raise ValueError(f"Invalid transaction type: {row[type_col]}")
        else:
            transaction["type"] = "income" if transaction["amount"] > 0 else "expense"

        if "category" in column_mapping:
            category_col = column_mapping["category"]
            if not pd.isna(row[category_col]):
                transaction["category"] = str(row[category_col]).strip().lower()
            else:
                transaction["category"] = categorize_transaction(description)
        else:
            transaction["category"] = categorize_transaction(description)

        return transaction

    def process_file(self, file: UploadFile) -> Dict:
        try:
            self.validate_file(file)

            # Step 2: Read file
            df = self.read_file_to_dataframe(file)

            column_mapping = self.validate_columns(df)

            valid_transactions = self.validate_data(df, column_mapping)

            self.processed_count = len(valid_transactions)

            return {
                "success": True,
                "message": f"File processed successfully. {len(valid_transactions)} valid transactions found.",
                "data": {
                    "transactions": valid_transactions,
                    "total_rows": len(df),
                    "valid_transactions": len(valid_transactions),
                    "validation_errors": self.validation_errors,
                    "column_mapping": column_mapping,
                },
            }

        except FileValidationError as e:
            return {
                "success": False,
                "message": str(e),
                "data": {
                    "transactions": [],
                    "total_rows": 0,
                    "valid_transactions": 0,
                    "validation_errors": [str(e)],
                    "column_mapping": {},
                },
            }
        except Exception as e:
            return {
                "success": False,
                "message": f"Unexpected error: {str(e)}",
                "data": {
                    "transactions": [],
                    "total_rows": 0,
                    "valid_transactions": 0,
                    "validation_errors": [str(e)],
                    "column_mapping": {},
                },
            }


file_processor = TransactionFileProcessor()

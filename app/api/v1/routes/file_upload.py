import io
from typing import List

import pandas as pd
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.crud import TransactionCRUD
from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.log_context import LogContext
from app.core.logger import log_error, log_success, log_warning
from app.core.responses import (
    StatusCodes,
    create_error_response,
    create_success_response,
)
from app.core.status_codes import StatusCode
from app.models.user import User
from app.schemas.transaction import TransactionCreate
from app.services.file_processor import file_processor

router = APIRouter()


@router.get("/template/csv")
async def download_csv_template(current_user: User = Depends(get_current_user)):
    """Download CSV template file for transaction uploads."""
    try:
        template_data = [
            {
                "date": "2024-11-16",
                "description": "Starbucks Coffee",
                "amount": -5.50,
                "type": "expense",
                "category": "coffee",
            },
            {
                "date": "2024-11-15",
                "description": "Salary Deposit",
                "amount": 3000.00,
                "type": "income",
                "category": "income",
            },
            {
                "date": "2024-11-14",
                "description": "Grocery Shopping",
                "amount": -85.30,
                "type": "expense",
                "category": "groceries",
            },
            {
                "date": "2024-11-13",
                "description": "Gas Station",
                "amount": -45.00,
                "type": "expense",
                "category": "gas",
            },
            {
                "date": "2024-11-12",
                "description": "Netflix Subscription",
                "amount": -15.99,
                "type": "expense",
                "category": "streaming",
            },
        ]

        df = pd.DataFrame(template_data)
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_content = csv_buffer.getvalue()

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "CSV template downloaded",
            LogContext(user_id=current_user.id),
        )

        return StreamingResponse(
            io.StringIO(csv_content),
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=transaction_template.csv"
            },
        )

    except Exception as e:
        log_error(
            StatusCode.INTERNAL_SERVER_ERROR,
            f"Failed to generate CSV template: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to generate CSV template",
                error_code=str(StatusCode.INTERNAL_SERVER_ERROR),
            ),
        )


@router.get("/template/excel")
async def download_excel_template(current_user: User = Depends(get_current_user)):
    """Download Excel template file for transaction uploads."""
    try:
        template_data = [
            {
                "date": "2024-11-16",
                "description": "Starbucks Coffee",
                "amount": -5.50,
                "type": "expense",
                "category": "coffee",
            },
            {
                "date": "2024-11-15",
                "description": "Salary Deposit",
                "amount": 3000.00,
                "type": "income",
                "category": "income",
            },
            {
                "date": "2024-11-14",
                "description": "Grocery Shopping",
                "amount": -85.30,
                "type": "expense",
                "category": "groceries",
            },
            {
                "date": "2024-11-13",
                "description": "Gas Station",
                "amount": -45.00,
                "type": "expense",
                "category": "gas",
            },
            {
                "date": "2024-11-12",
                "description": "Netflix Subscription",
                "amount": -15.99,
                "type": "expense",
                "category": "streaming",
            },
        ]

        df = pd.DataFrame(template_data)
        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            df.to_excel(writer, sheet_name="Transactions", index=False)

            instructions = pd.DataFrame(
                [
                    {
                        "Field": "date",
                        "Description": "Transaction date",
                        "Format": "YYYY-MM-DD or MM/DD/YYYY",
                        "Example": "2024-11-16",
                    },
                    {
                        "Field": "description",
                        "Description": "Transaction description/merchant",
                        "Format": "Text",
                        "Example": "Starbucks Coffee",
                    },
                    {
                        "Field": "amount",
                        "Description": "Transaction amount (negative for expenses)",
                        "Format": "Number",
                        "Example": "-15.50",
                    },
                    {
                        "Field": "type",
                        "Description": "Transaction type",
                        "Format": "income/expense",
                        "Example": "expense",
                    },
                    {
                        "Field": "category",
                        "Description": "Category (optional - auto-categorized)",
                        "Format": "Text",
                        "Example": "coffee",
                    },
                ]
            )
            instructions.to_excel(writer, sheet_name="Instructions", index=False)

        excel_content = excel_buffer.getvalue()

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Excel template downloaded",
            LogContext(user_id=current_user.id),
        )

        return StreamingResponse(
            io.BytesIO(excel_content),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": "attachment; filename=transaction_template.xlsx"
            },
        )

    except Exception as e:
        log_error(
            StatusCode.INTERNAL_SERVER_ERROR,
            f"Failed to generate Excel template: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to generate Excel template",
                error_code=str(StatusCode.INTERNAL_SERVER_ERROR),
            ),
        )


@router.post("/upload")
async def upload_transactions_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload and process transaction file (CSV/Excel)."""
    try:
        result = file_processor.process_file(file)

        if not result["success"]:
            log_warning(
                StatusCode.FILE_PROCESSING_FAILED,
                f"File processing failed: {result['message']}",
                LogContext(
                    user_id=current_user.id,
                    extra={
                        "filename": file.filename,
                        "file_size": file.size,
                        "errors": result["data"]["validation_errors"],
                    },
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message=result["message"],
                    error_code=str(StatusCode.FILE_PROCESSING_FAILED),
                    details=result["data"],
                ),
            )

        transactions_data = result["data"]["transactions"]

        log_success(
            StatusCode.FILE_UPLOAD_SUCCESS,
            f"File processed successfully: {len(transactions_data)} transactions",
            LogContext(
                user_id=current_user.id,
                extra={
                    "filename": file.filename,
                    "file_size": file.size,
                    "transaction_count": len(transactions_data),
                    "total_rows": result["data"]["total_rows"],
                },
            ),
        )

        return create_success_response(
            message=f"File processed successfully. {len(transactions_data)} transactions ready for import.",
            data={
                "file_info": {
                    "filename": file.filename,
                    "size": file.size,
                    "total_rows": result["data"]["total_rows"],
                },
                "processing_summary": {
                    "valid_transactions": result["data"]["valid_transactions"],
                    "validation_errors": result["data"]["validation_errors"],
                    "column_mapping": result["data"]["column_mapping"],
                },
                "transactions": transactions_data[:10],
                "preview_only": len(transactions_data) > 10,
            },
        )

    except Exception as e:
        log_error(
            StatusCode.FILE_UPLOAD_FAILED,
            f"File upload failed: {str(e)}",
            LogContext(
                user_id=current_user.id,
                extra={
                    "filename": file.filename,
                    "file_size": file.size,
                    "error": str(e),
                },
            ),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to process uploaded file",
                error_code=str(StatusCode.FILE_UPLOAD_FAILED),
            ),
        )


@router.post("/import")
async def import_transactions(
    transactions: List[dict],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Import processed transactions into the database."""
    try:
        imported_count = 0
        failed_imports = []

        for i, transaction_data in enumerate(transactions):
            try:
                transaction_create = TransactionCreate(
                    amount=transaction_data["amount"],
                    description=transaction_data["description"],
                    category=transaction_data.get("category", "Uncategorized"),
                    type=transaction_data["type"],
                )

                db_transaction = TransactionCRUD.create(
                    db=db, transaction=transaction_create, user_id=current_user.id
                )

                if "date" in transaction_data:
                    db_transaction.date = transaction_data["date"]
                    db.commit()

                imported_count += 1

            except Exception as e:
                failed_imports.append(
                    {"index": i, "transaction": transaction_data, "error": str(e)}
                )

        if imported_count == 0:
            log_error(
                StatusCode.FILE_PROCESSING_FAILED,
                "No transactions could be imported",
                LogContext(
                    user_id=current_user.id, extra={"failed_count": len(failed_imports)}
                ),
            )
            raise HTTPException(
                status_code=StatusCodes.UNPROCESSABLE_ENTITY,
                detail=create_error_response(
                    message="No transactions could be imported",
                    error_code=str(StatusCode.FILE_PROCESSING_FAILED),
                    details={"failed_imports": failed_imports[:5]},
                ),
            )

        log_success(
            StatusCode.SUCCESS_CREATED,
            f"Imported {imported_count} transactions",
            LogContext(
                user_id=current_user.id,
                extra={
                    "imported_count": imported_count,
                    "failed_count": len(failed_imports),
                    "total_attempted": len(transactions),
                },
            ),
        )

        return create_success_response(
            message=f"Successfully imported {imported_count} transactions",
            data={
                "import_summary": {
                    "total_attempted": len(transactions),
                    "successfully_imported": imported_count,
                    "failed_imports": len(failed_imports),
                },
                "failed_imports": failed_imports[:5] if failed_imports else [],
            },
        )

    except Exception as e:
        log_error(
            StatusCode.FILE_PROCESSING_FAILED,
            f"Transaction import failed: {str(e)}",
            LogContext(user_id=current_user.id, extra={"error": str(e)}),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to import transactions",
                error_code=str(StatusCode.FILE_PROCESSING_FAILED),
            ),
        )


@router.get("/template")
async def download_template(current_user: User = Depends(get_current_user)):
    """Get CSV template for transaction uploads."""
    try:
        template_data = {
            "template_info": {
                "description": "CSV template for transaction uploads",
                "required_columns": ["date", "description", "amount", "type"],
                "optional_columns": ["category"],
                "supported_formats": [".csv", ".xlsx", ".xls"],
                "max_file_size": "5MB",
                "max_rows": 1000,
            },
            "column_specifications": {
                "date": {
                    "description": "Transaction date",
                    "format": "YYYY-MM-DD or MM/DD/YYYY",
                    "example": "2024-11-16",
                },
                "description": {
                    "description": "Transaction description/merchant",
                    "format": "Text",
                    "example": "Starbucks Coffee",
                },
                "amount": {
                    "description": "Transaction amount (positive for income, negative for expenses)",
                    "format": "Number",
                    "example": "-15.50",
                },
                "type": {
                    "description": "Transaction type",
                    "format": "income/expense or credit/debit",
                    "example": "expense",
                },
                "category": {
                    "description": "Transaction category (optional - will be auto-categorized if not provided)",
                    "format": "Text",
                    "example": "coffee",
                },
            },
            "sample_data": [
                {
                    "date": "2024-11-16",
                    "description": "Starbucks Coffee",
                    "amount": -5.50,
                    "type": "expense",
                    "category": "coffee",
                },
                {
                    "date": "2024-11-15",
                    "description": "Salary Deposit",
                    "amount": 3000.00,
                    "type": "income",
                    "category": "income",
                },
                {
                    "date": "2024-11-14",
                    "description": "Grocery Shopping",
                    "amount": -85.30,
                    "type": "expense",
                    "category": "groceries",
                },
            ],
        }

        log_success(
            StatusCode.SUCCESS_OPERATION,
            "Template downloaded",
            LogContext(user_id=current_user.id),
        )

        return create_success_response(
            message="Transaction upload template retrieved successfully",
            data=template_data,
        )

    except Exception as e:
        log_error(
            StatusCode.INTERNAL_SERVER_ERROR,
            f"Failed to generate template: {str(e)}",
            LogContext(user_id=current_user.id),
        )
        raise HTTPException(
            status_code=StatusCodes.INTERNAL_SERVER_ERROR,
            detail=create_error_response(
                message="Failed to generate template",
                error_code=str(StatusCode.INTERNAL_SERVER_ERROR),
            ),
        )

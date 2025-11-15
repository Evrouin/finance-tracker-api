import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.responses import create_success_response
from app.models.transaction import Transaction
from app.models.user import User
from app.services.file_processor import file_processor

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/upload", response_model=dict)
async def upload_transactions_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Processing file upload for user {current_user.id}: {file.filename}")

    try:
        result = file_processor.process_file(file)

        if not result["success"]:
            logger.warning(f"File validation failed: {result['message']}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"]
            )

        transactions_data = result["data"]

        logger.info(
            f"File processed successfully: {transactions_data['valid_transactions']} transactions"
        )

        return create_success_response(
            message=f"File validated successfully. {transactions_data['valid_transactions']} transactions ready for import.",
            data={
                "file_info": {
                    "filename": file.filename,
                    "size": file.size,
                    "total_rows": transactions_data["total_rows"],
                    "valid_transactions": transactions_data["valid_transactions"],
                    "validation_errors_count": len(
                        transactions_data["validation_errors"]
                    ),
                },
                "column_mapping": transactions_data["column_mapping"],
                "validation_errors": transactions_data["validation_errors"][
                    :10
                ],  # First 10 errors
                "sample_transactions": transactions_data["transactions"][
                    :5
                ],  # First 5 transactions as preview
                "ready_for_import": True,
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload failed for user {current_user.id}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"File processing failed: {str(e)}",
        )


@router.post("/import", response_model=dict)
async def import_transactions(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    logger.info(f"Importing transactions for user {current_user.id}: {file.filename}")

    try:
        result = file_processor.process_file(file)

        if not result["success"]:
            logger.warning(f"File validation failed during import: {result['message']}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail=result["message"]
            )

        transactions_data = result["data"]["transactions"]

        saved_transactions = []
        for trans_data in transactions_data:
            transaction = Transaction(
                user_id=current_user.id,
                amount=trans_data["amount"],
                description=trans_data["description"],
                category=trans_data["category"],
                type=trans_data["type"],
                date=trans_data["date"],
            )
            db.add(transaction)
            saved_transactions.append(transaction)

        db.commit()

        logger.info(
            f"Successfully imported {len(saved_transactions)} transactions for user {current_user.id}"
        )

        return create_success_response(
            message=f"Successfully imported {len(saved_transactions)} transactions from {file.filename}",
            data={
                "imported_count": len(saved_transactions),
                "file_info": {
                    "filename": file.filename,
                    "size": file.size,
                    "total_rows": result["data"]["total_rows"],
                    "validation_errors_count": len(result["data"]["validation_errors"]),
                },
                "validation_errors": result["data"]["validation_errors"][:5]
                if result["data"]["validation_errors"]
                else [],
                "import_summary": {
                    "total_processed": len(transactions_data),
                    "successfully_imported": len(saved_transactions),
                    "categories_used": list(
                        set(t["category"] for t in transactions_data)
                    ),
                },
            },
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transaction import failed for user {current_user.id}: {str(e)}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Import failed: {str(e)}",
        )


@router.get("/template")
async def download_template():
    return create_success_response(
        message="Transaction import template information",
        data={
            "template_info": {
                "supported_formats": ["CSV", "XLSX", "XLS"],
                "max_file_size": "5MB",
                "max_rows": 1000,
                "required_columns": {
                    "date": {
                        "description": "Transaction date",
                        "format": "YYYY-MM-DD, MM/DD/YYYY, or DD/MM/YYYY",
                        "examples": ["2024-01-15", "01/15/2024", "15/01/2024"],
                    },
                    "description": {
                        "description": "Transaction description or merchant name",
                        "examples": [
                            "Starbucks Coffee",
                            "Walmart Supercenter",
                            "Salary Deposit",
                        ],
                    },
                    "amount": {
                        "description": "Transaction amount (positive for income, negative for expenses)",
                        "examples": ["-45.67", "2500.00", "-12.99"],
                    },
                    "type": {
                        "description": "Transaction type",
                        "allowed_values": [
                            "income",
                            "expense",
                            "credit",
                            "debit",
                            "+",
                            "-",
                        ],
                    },
                },
                "optional_columns": {
                    "category": {
                        "description": "Transaction category (will be auto-categorized if not provided)",
                        "examples": ["food", "transport", "income", "utilities"],
                    }
                },
            },
            "download_links": {
                "csv": "/api/v1/files/template/csv",
                "excel": "/api/v1/files/template/excel",
            },
            "sample_csv": """date,description,amount,type,category
2024-01-15,Starbucks Coffee,-5.50,expense,food
2024-01-15,Salary Deposit,2500.00,income,income
2024-01-16,Uber Ride,-12.00,expense,transport""",
        },
    )


@router.get("/template/csv")
async def download_csv_template():
    import io

    from fastapi.responses import StreamingResponse

    csv_content = """
    date,description,amount,type,category
    2024-01-15,Starbucks Coffee,-5.50,expense,food
    2024-01-15,Salary Deposit,2500.00,income,income
    2024-01-16,Uber Ride,-12.00,expense,transport
    2024-01-16,Walmart Supercenter,-45.67,expense,groceries
    2024-01-17,Netflix Subscription,-15.99,expense,entertainment
    """

    return StreamingResponse(
        io.BytesIO(csv_content.encode("utf-8")),
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=transaction_template.csv"
        },
    )


@router.get("/template/excel")
async def download_excel_template():
    import io

    import pandas as pd
    from fastapi.responses import StreamingResponse

    sample_data = {
        "date": ["2024-01-15", "2024-01-15", "2024-01-16", "2024-01-16", "2024-01-17"],
        "description": [
            "Starbucks Coffee",
            "Salary Deposit",
            "Uber Ride",
            "Walmart Supercenter",
            "Netflix Subscription",
        ],
        "amount": [-5.50, 2500.00, -12.00, -45.67, -15.99],
        "type": ["expense", "income", "expense", "expense", "expense"],
        "category": ["food", "income", "transport", "groceries", "entertainment"],
    }

    df = pd.DataFrame(sample_data)

    excel_buffer = io.BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Transactions", index=False)

    excel_buffer.seek(0)

    return StreamingResponse(
        excel_buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=transaction_template.xlsx"
        },
    )

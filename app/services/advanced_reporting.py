import io
from datetime import datetime, timedelta
from typing import Dict

import pandas as pd
from sqlalchemy import and_, extract
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.decorators import cached_response
from app.models.budget import Budget
from app.models.transaction import Transaction


class AdvancedReportingService:
    def __init__(self):
        self.report_types = [
            "monthly_summary",
            "yearly_summary",
            "category_analysis",
            "budget_performance",
            "spending_trends",
            "complete_financial_report",
        ]

    @cached_response("monthly_report", settings.CACHE_TTL_REPORTS)
    def generate_monthly_report(
        self, db: Session, user_id: int, year: int, month: int
    ) -> Dict:
        transactions = (
            db.query(Transaction)
            .filter(
                and_(
                    Transaction.user_id == user_id,
                    extract("year", Transaction.date) == year,
                    extract("month", Transaction.date) == month,
                )
            )
            .all()
        )

        income_total = float(sum(t.amount for t in transactions if t.type == "income"))
        expense_total = float(
            sum(abs(t.amount) for t in transactions if t.type == "expense")
        )
        net_income = income_total - expense_total

        category_breakdown = {}
        for transaction in transactions:
            category = transaction.category
            if category not in category_breakdown:
                category_breakdown[category] = {"count": 0, "total": 0}
            category_breakdown[category]["count"] += 1
            category_breakdown[category]["total"] += float(abs(transaction.amount))

        budgets = (
            db.query(Budget)
            .filter(and_(Budget.user_id == user_id, Budget.is_active))
            .all()
        )

        budget_analysis = {}
        for budget in budgets:
            category_spending = float(
                sum(
                    abs(t.amount)
                    for t in transactions
                    if t.category == budget.category and t.type == "expense"
                )
            )
            budget_analysis[budget.category] = {
                "budgeted": float(budget.amount),
                "spent": category_spending,
                "remaining": float(budget.amount) - category_spending,
                "percentage_used": (
                    (category_spending / float(budget.amount)) * 100
                    if budget.amount > 0
                    else 0
                ),
            }

        return {
            "period": f"{year}-{month:02d}",
            "summary": {
                "total_income": income_total,
                "total_expenses": expense_total,
                "net_income": net_income,
                "transaction_count": len(transactions),
            },
            "category_breakdown": category_breakdown,
            "budget_analysis": budget_analysis,
            "transactions": [
                {
                    "date": t.date.isoformat(),
                    "description": t.description,
                    "amount": float(t.amount),
                    "category": t.category,
                    "type": t.type,
                }
                for t in transactions
            ],
        }

    @cached_response("yearly_report", settings.CACHE_TTL_REPORTS)
    def generate_yearly_report(self, db: Session, user_id: int, year: int) -> Dict:
        transactions = (
            db.query(Transaction)
            .filter(
                and_(
                    Transaction.user_id == user_id,
                    extract("year", Transaction.date) == year,
                )
            )
            .all()
        )

        monthly_data = {}
        for month in range(1, 13):
            month_transactions = [t for t in transactions if t.date.month == month]
            monthly_income = float(
                sum(t.amount for t in month_transactions if t.type == "income")
            )
            monthly_expenses = float(
                sum(abs(t.amount) for t in month_transactions if t.type == "expense")
            )

            monthly_data[f"{year}-{month:02d}"] = {
                "income": monthly_income,
                "expenses": monthly_expenses,
                "net": monthly_income - monthly_expenses,
                "transaction_count": len(month_transactions),
            }

        total_income = float(sum(t.amount for t in transactions if t.type == "income"))
        total_expenses = float(
            sum(abs(t.amount) for t in transactions if t.type == "expense")
        )

        category_totals = {}
        for transaction in transactions:
            category = transaction.category
            if category not in category_totals:
                category_totals[category] = 0
            category_totals[category] += float(abs(transaction.amount))

        return {
            "year": year,
            "summary": {
                "total_income": total_income,
                "total_expenses": total_expenses,
                "net_income": total_income - total_expenses,
                "transaction_count": len(transactions),
                "average_monthly_income": total_income / 12,
                "average_monthly_expenses": total_expenses / 12,
            },
            "monthly_breakdown": monthly_data,
            "category_totals": category_totals,
        }

    @cached_response("budget_performance", settings.CACHE_TTL_REPORTS)
    def generate_budget_performance_report(
        self, db: Session, user_id: int, months: int = 6
    ) -> Dict:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=months * 30)

        budgets = (
            db.query(Budget)
            .filter(and_(Budget.user_id == user_id, Budget.is_active))
            .all()
        )

        transactions = (
            db.query(Transaction)
            .filter(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.date >= start_date,
                    Transaction.type == "expense",
                )
            )
            .all()
        )

        budget_performance = {}
        for budget in budgets:
            category_transactions = [
                t for t in transactions if t.category == budget.category
            ]
            total_spent = float(sum(abs(t.amount) for t in category_transactions))
            monthly_budget = float(budget.amount)
            total_budget = monthly_budget * months

            budget_performance[budget.category] = {
                "monthly_budget": monthly_budget,
                "total_budget_period": total_budget,
                "total_spent": total_spent,
                "remaining": total_budget - total_spent,
                "percentage_used": (
                    (total_spent / total_budget) * 100 if total_budget > 0 else 0
                ),
                "average_monthly_spending": total_spent / months,
                "transaction_count": len(category_transactions),
            }

        return {
            "period": f"{start_date.strftime('%Y-%m')} to {end_date.strftime('%Y-%m')}",
            "months_analyzed": months,
            "budget_performance": budget_performance,
        }

    def export_to_excel(self, report_data: Dict, report_type: str) -> io.BytesIO:
        excel_buffer = io.BytesIO()

        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            if report_type == "monthly_summary":
                self._export_monthly_to_excel(writer, report_data)
            elif report_type == "yearly_summary":
                self._export_yearly_to_excel(writer, report_data)
            elif report_type == "budget_performance":
                self._export_budget_performance_to_excel(writer, report_data)
            elif report_type == "complete_financial_report":
                self._export_complete_report_to_excel(writer, report_data)

        excel_buffer.seek(0)
        return excel_buffer

    def _export_monthly_to_excel(self, writer: pd.ExcelWriter, data: Dict):
        # Summary sheet
        summary_df = pd.DataFrame([data["summary"]])
        summary_df.to_excel(writer, sheet_name="Summary", index=False)

        if data["category_breakdown"]:
            category_df = pd.DataFrame.from_dict(
                data["category_breakdown"], orient="index"
            )
            category_df.to_excel(writer, sheet_name="Categories", index=True)

        # Budget analysis
        if data["budget_analysis"]:
            budget_df = pd.DataFrame.from_dict(data["budget_analysis"], orient="index")
            budget_df.to_excel(writer, sheet_name="Budget Analysis", index=True)

        if data["transactions"]:
            transactions_df = pd.DataFrame(data["transactions"])
            transactions_df.to_excel(writer, sheet_name="Transactions", index=False)

    def _export_yearly_to_excel(self, writer: pd.ExcelWriter, data: Dict):
        # Summary sheet
        summary_df = pd.DataFrame([data["summary"]])
        summary_df.to_excel(writer, sheet_name="Yearly Summary", index=False)

        monthly_df = pd.DataFrame.from_dict(data["monthly_breakdown"], orient="index")
        monthly_df.to_excel(writer, sheet_name="Monthly Breakdown", index=True)

        category_df = pd.DataFrame(
            list(data["category_totals"].items()), columns=["Category", "Total Amount"]
        )
        category_df.to_excel(writer, sheet_name="Category Totals", index=False)

    def _export_budget_performance_to_excel(self, writer: pd.ExcelWriter, data: Dict):
        budget_df = pd.DataFrame.from_dict(data["budget_performance"], orient="index")
        budget_df.to_excel(writer, sheet_name="Budget Performance", index=True)

    def _export_complete_report_to_excel(self, writer: pd.ExcelWriter, data: Dict):
        for sheet_name, sheet_data in data.items():
            if isinstance(sheet_data, dict):
                df = pd.DataFrame.from_dict(sheet_data, orient="index")
            elif isinstance(sheet_data, list):
                df = pd.DataFrame(sheet_data)
            else:
                df = pd.DataFrame([sheet_data])

            df.to_excel(
                writer, sheet_name=sheet_name[:31], index=True
            )  # Excel sheet name limit


advanced_reporting = AdvancedReportingService()

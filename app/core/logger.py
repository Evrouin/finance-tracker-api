import json
import logging
import sys
from datetime import datetime
from typing import Optional

from app.core.log_context import LogContext
from app.core.status_codes import LogLevel, StatusCode


class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "service": "finance_tracker_api",
            "message": record.getMessage(),
        }

        if hasattr(record, "context"):
            log_entry.update(record.context)

        if hasattr(record, "status_code"):
            log_entry["status_code"] = record.status_code

        return json.dumps(log_entry)


class FinanceLogger:
    def __init__(self, name: str = "finance_tracker", use_json: bool = False):
        self.logger = logging.getLogger(name)
        self.use_json = use_json
        self._setup_logger()

    def _setup_logger(self):
        if not self.logger.handlers:
            handler = logging.StreamHandler(sys.stdout)

            if self.use_json:
                formatter = JSONFormatter()
            else:
                formatter = logging.Formatter(
                    fmt="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                    datefmt="%Y-%m-%d %H:%M:%S",
                )

            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    def _get_log_level(self, status_code: StatusCode) -> int:
        level_mapping = {
            LogLevel.DEBUG: logging.DEBUG,
            LogLevel.INFO: logging.INFO,
            LogLevel.WARNING: logging.WARNING,
            LogLevel.ERROR: logging.ERROR,
            LogLevel.CRITICAL: logging.CRITICAL,
        }
        return level_mapping.get(status_code.severity, logging.INFO)

    def log(
        self,
        status_code: StatusCode,
        message: Optional[str] = None,
        context: Optional[LogContext] = None,
        **extra_context,
    ):
        log_message = message or status_code.default_message

        level = self._get_log_level(status_code)

        log_context = {}
        if context:
            log_context.update(context.to_dict())
        if extra_context:
            log_context.update(extra_context)

        formatted_message = f"[{status_code.code}] {log_message}"

        if self.use_json:
            record = self.logger.makeRecord(
                self.logger.name, level, "", 0, formatted_message, (), None
            )
            record.context = log_context
            record.status_code = status_code.code
            self.logger.handle(record)
        else:
            if log_context:
                context_str = " | ".join([f"{k}={v}" for k, v in log_context.items()])
                formatted_message += f" | {context_str}"

            self.logger.log(level, formatted_message)

    def success(
        self,
        status_code: StatusCode,
        message: Optional[str] = None,
        context: Optional[LogContext] = None,
        **extra,
    ):
        self.log(status_code, message, context, **extra)

    def error(
        self,
        status_code: StatusCode,
        message: Optional[str] = None,
        context: Optional[LogContext] = None,
        **extra,
    ):
        self.log(status_code, message, context, **extra)

    def warning(
        self,
        status_code: StatusCode,
        message: Optional[str] = None,
        context: Optional[LogContext] = None,
        **extra,
    ):
        self.log(status_code, message, context, **extra)

    def log_auth_attempt(
        self, email: str, success: bool, ip_address: Optional[str] = None
    ):
        from app.core.status_codes import StatusCode

        context = LogContext(ip_address=ip_address, extra={"email": email})

        if success:
            self.success(StatusCode.SUCCESS_OPERATION, "User login successful", context)
        else:
            self.warning(
                StatusCode.AUTH_INVALID_CREDENTIALS,
                "Login attempt failed",
                context,
            )

    def log_transaction_created(self, user_id: int, transaction_id: int, amount: float):
        from app.core.status_codes import StatusCode

        context = LogContext.for_transaction(user_id, transaction_id, amount)
        self.success(StatusCode.SUCCESS_CREATED, "Transaction created", context)

    def log_budget_alert(
        self, user_id: int, category: str, spent: float, budget: float
    ):
        from app.core.status_codes import StatusCode

        context = LogContext.for_budget(user_id, category=category)
        context.add_extra(
            spent=spent,
            budget=budget,
            percentage=round((spent / budget) * 100, 2),
        )

        if spent >= budget:
            self.warning(StatusCode.BUDGET_EXCEEDED, "Budget limit exceeded", context)
        else:
            self.warning(
                StatusCode.BUDGET_THRESHOLD_REACHED,
                "Budget threshold reached",
                context,
            )

    def log_api_request(
        self,
        method: str,
        endpoint: str,
        user_id: Optional[int] = None,
        status_code: Optional[int] = None,
        response_time: Optional[float] = None,
    ):
        from app.core.status_codes import StatusCode

        context = LogContext(
            user_id=user_id,
            method=method,
            endpoint=endpoint,
            status_code=status_code,
            response_time_ms=response_time,
        )

        self.log(StatusCode.SUCCESS_OPERATION, "API request processed", context)


logger = FinanceLogger(use_json=False)  # Text logging for development
json_logger = FinanceLogger(use_json=True)  # JSON logging for production


def log(
    status_code: StatusCode,
    message: Optional[str] = None,
    context: Optional[LogContext] = None,
    **extra,
):
    logger.log(status_code, message, context, **extra)


def log_success(
    status_code: StatusCode,
    message: Optional[str] = None,
    context: Optional[LogContext] = None,
    **extra,
):
    logger.success(status_code, message, context, **extra)


def log_error(
    status_code: StatusCode,
    message: Optional[str] = None,
    context: Optional[LogContext] = None,
    **extra,
):
    logger.error(status_code, message, context, **extra)


def log_warning(
    status_code: StatusCode,
    message: Optional[str] = None,
    context: Optional[LogContext] = None,
    **extra,
):
    logger.warning(status_code, message, context, **extra)

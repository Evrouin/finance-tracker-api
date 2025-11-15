import time
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.log_context import LogContext
from app.core.logger import logger
from app.core.status_codes import StatusCode


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()

        context = LogContext.from_request(request)

        logger.log(
            StatusCode.SUCCESS_OPERATION,
            "Incoming API request",
            context,
            event="request_start",
        )

        try:
            response = await call_next(request)

            response_time = (time.time() - start_time) * 1000

            context.status_code = response.status_code
            context.response_time_ms = round(response_time, 2)

            if response.status_code >= 400:
                logger.warning(
                    StatusCode.API_INVALID_REQUEST,
                    f"API request failed with status {response.status_code}",
                    context,
                    event="request_error",
                )
            else:
                logger.log(
                    StatusCode.SUCCESS_OPERATION,
                    "API request completed",
                    context,
                    event="request_complete",
                )

            return response

        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            context.response_time_ms = round(response_time, 2)

            logger.error(
                StatusCode.API_REQUEST_TIMEOUT,
                f"API request failed with exception: {str(e)}",
                context,
                event="request_exception",
                error=str(e),
            )

            raise

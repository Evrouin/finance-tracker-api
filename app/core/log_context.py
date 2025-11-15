import uuid
from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional


@dataclass
class LogContext:
    request_id: Optional[str] = None
    user_id: Optional[int] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None

    method: Optional[str] = None
    endpoint: Optional[str] = None
    status_code: Optional[int] = None
    response_time_ms: Optional[float] = None

    transaction_id: Optional[int] = None
    budget_id: Optional[int] = None
    category: Optional[str] = None
    amount: Optional[float] = None

    service: Optional[str] = "finance_tracker_api"
    version: Optional[str] = None
    environment: Optional[str] = None

    extra: Optional[Dict[str, Any]] = None

    def __post_init__(self):
        if self.request_id is None:
            self.request_id = str(uuid.uuid4())[:8]

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        return {k: v for k, v in data.items() if v is not None}

    def add_extra(self, **kwargs) -> "LogContext":
        if self.extra is None:
            self.extra = {}
        self.extra.update(kwargs)
        return self

    @classmethod
    def from_request(cls, request, user_id: Optional[int] = None) -> "LogContext":
        return cls(
            user_id=user_id,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            method=request.method,
            endpoint=str(request.url.path),
        )

    @classmethod
    def for_transaction(
        cls,
        user_id: int,
        transaction_id: Optional[int] = None,
        amount: Optional[float] = None,
    ) -> "LogContext":
        return cls(user_id=user_id, transaction_id=transaction_id, amount=amount)

    @classmethod
    def for_budget(
        cls,
        user_id: int,
        budget_id: Optional[int] = None,
        category: Optional[str] = None,
    ) -> "LogContext":
        return cls(user_id=user_id, budget_id=budget_id, category=category)

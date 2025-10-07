from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import uuid
from datetime import datetime


class TransactionStatus(str, Enum):
    SUCCESS = "success"
    FAILURE = "failure"


@dataclass
class User:
    name: str
    balance: float = 0.0
    pin_hash: str = field(default="")
    pin_salt: str = field(default="")


@dataclass
class Transaction:
    id: str
    amount: float
    sender: str
    recipient: str
    status: TransactionStatus
    timestamp: datetime
    reason: Optional[str] = None

    @staticmethod
    def create(amount: float, sender: str, recipient: str, status: TransactionStatus, reason: Optional[str] = None) -> "Transaction":
        return Transaction(
            id=str(uuid.uuid4()),
            amount=amount,
            sender=sender,
            recipient=recipient,
            status=status,
            timestamp=datetime.utcnow(),
            reason=reason,
        )



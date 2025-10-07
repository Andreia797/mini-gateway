from __future__ import annotations

import logging
from typing import Dict, List, Optional

from .models import Transaction, TransactionStatus, User
from .security import (
    TokenManager,
    generate_salt,
    hash_pin_with_salt,
    verify_pin,
)


class PaymentGateway:
    def __init__(self, logger: Optional[logging.Logger] = None):
        self._users: Dict[str, User] = {}
        self._transactions: List[Transaction] = []
        self.token_manager = TokenManager()

        self.logger = logger or logging.getLogger("payment_gateway")
        self.logger.setLevel(logging.INFO)

    def ensure_user(self, name: str) -> User:
        user = self._users.get(name)
        if user is None:
            raise ValueError(f"User '{name}' does not exist")
        return user

    def create_user(self, name: str, pin: str) -> User:
        if name in self._users:
            raise ValueError("User already exists")
        if not name:
            raise ValueError("Name required")
        if not pin or len(pin) < 4:
            raise ValueError("PIN must have at least 4 digits")

        salt = generate_salt()
        pin_hash = hash_pin_with_salt(pin, salt)
        user = User(name=name, balance=0.0, pin_hash=pin_hash, pin_salt=salt)
        self._users[name] = user
        return user

    def deposit(self, name: str, amount: float) -> float:
        if amount <= 0:
            raise ValueError("Amount must be positive")
        user = self.ensure_user(name)
        user.balance += float(amount)
        return user.balance

    def list_users(self) -> List[User]:
        return list(self._users.values())

    def list_transactions(self) -> List[Transaction]:
        return list(self._transactions)

    def generate_token(self, name: str, pin: str, ttl_seconds: int = 300) -> str:
        user = self.ensure_user(name)
        if not verify_pin(pin, user.pin_salt, user.pin_hash):
            raise ValueError("Invalid PIN")
        return self.token_manager.generate_token(owner=name, ttl_seconds=ttl_seconds)

    def _log_transaction(self, tx: Transaction) -> None:
        reason_suffix = f" reason={tx.reason}" if tx.reason else ""
        self.logger.info(
            f"tx_id={tx.id} amount={tx.amount} sender={tx.sender} recipient={tx.recipient} status={tx.status}{reason_suffix}"
        )

    def pay(self, sender_name: str, recipient_name: str, amount: float, token_or_pin: str) -> Transaction:
        sender = self.ensure_user(sender_name)
        recipient = self.ensure_user(recipient_name)

        amount_float = float(amount)
        if amount_float <= 0:
            tx = Transaction.create(amount_float, sender_name, recipient_name, TransactionStatus.FAILURE, reason="invalid_amount")
            self._transactions.append(tx)
            self._log_transaction(tx)
            return tx

        # authenticate using token or pin
        is_authenticated = False
        if len(token_or_pin) >= 16 and self.token_manager.validate_token(token_or_pin, owner=sender_name):
            is_authenticated = True
            # optional: revoke single-use token
            self.token_manager.revoke(token_or_pin)
        elif verify_pin(token_or_pin, sender.pin_salt, sender.pin_hash):
            is_authenticated = True

        if not is_authenticated:
            tx = Transaction.create(amount_float, sender_name, recipient_name, TransactionStatus.FAILURE, reason="auth_failed")
            self._transactions.append(tx)
            self._log_transaction(tx)
            return tx

        if sender.balance < amount_float:
            tx = Transaction.create(amount_float, sender_name, recipient_name, TransactionStatus.FAILURE, reason="insufficient_funds")
            self._transactions.append(tx)
            self._log_transaction(tx)
            return tx

        sender.balance -= amount_float
        recipient.balance += amount_float
        tx = Transaction.create(amount_float, sender_name, recipient_name, TransactionStatus.SUCCESS)
        self._transactions.append(tx)
        self._log_transaction(tx)
        return tx



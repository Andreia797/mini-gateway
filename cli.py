import logging
import os
import sys
from typing import List

from payment_gateway_simulation.gateway import PaymentGateway


def setup_logging() -> None:
    os.makedirs("logs", exist_ok=True)
    logger = logging.getLogger("payment_gateway")
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler("logs/transactions.log", encoding="utf-8")
    formatter = logging.Formatter("%(asctime)s %(message)s")
    handler.setFormatter(formatter)
    if not logger.handlers:
        logger.addHandler(handler)


def print_help() -> None:
    print("Commands:")
    print("  help")
    print("  create_user <name> <pin>")
    print("  deposit <name> <amount>")
    print("  list_users")
    print("  token <name> <pin> [ttl_seconds]")
    print("  pay <sender> <recipient> <amount> <token_or_pin>")
    print("  list_tx")
    print("  exit")


def parse_float(value: str) -> float:
    try:
        return float(value)
    except ValueError:
        raise ValueError("Amount must be a number")


def main(argv: List[str]) -> int:
    setup_logging()
    gateway = PaymentGateway()
    print("Mini Gateway de Pagamentos - CLI. Digite 'help' para ajuda.")
    while True:
        try:
            raw = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not raw:
            continue
        parts = raw.split()
        cmd = parts[0].lower()
        try:
            if cmd == "help":
                print_help()
            elif cmd == "create_user" and len(parts) == 3:
                name, pin = parts[1], parts[2]
                gateway.create_user(name, pin)
                print(f"Utilizador '{name}' criado.")
            elif cmd == "deposit" and len(parts) == 3:
                name, amount_s = parts[1], parts[2]
                new_balance = gateway.deposit(name, parse_float(amount_s))
                print(f"Saldo de '{name}': {new_balance:.2f}")
            elif cmd == "list_users":
                users = gateway.list_users()
                if not users:
                    print("(sem utilizadores)")
                for u in users:
                    print(f"- {u.name}: {u.balance:.2f}")
            elif cmd == "token" and (len(parts) == 3 or len(parts) == 4):
                name, pin = parts[1], parts[2]
                ttl = int(parts[3]) if len(parts) == 4 else 300
                token = gateway.generate_token(name, pin, ttl_seconds=ttl)
                print(f"Token: {token}")
            elif cmd == "pay" and len(parts) == 5:
                sender, recipient, amount_s, token_or_pin = parts[1], parts[2], parts[3], parts[4]
                tx = gateway.pay(sender, recipient, parse_float(amount_s), token_or_pin)
                print(f"Transação {tx.status} (id={tx.id})")
                if tx.reason:
                    print(f"  Motivo: {tx.reason}")
            elif cmd == "list_tx":
                txs = gateway.list_transactions()
                if not txs:
                    print("(sem transações)")
                for tx in txs:
                    base = f"{tx.timestamp.isoformat()} id={tx.id} {tx.sender}->{tx.recipient} {tx.amount:.2f} {tx.status}"
                    if tx.reason:
                        base += f" ({tx.reason})"
                    print(base)
            elif cmd == "exit":
                break
            else:
                print("Comando inválido. Digite 'help'.")
        except Exception as exc:
            print(f"Erro: {exc}")
    print("Até breve!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))



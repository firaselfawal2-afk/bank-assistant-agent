import os
import sys
from db import run_query
import requests

POLICY_API_URL = os.getenv("POLICY_API_URL", "http://localhost:8000/ask")
def get_balance(customer_name: str) -> list:
    """Get all accounts and balances for a customer."""
    print(f"    get_balance({customer_name})", file=sys.stderr)
    
    rows = run_query(
        """
        SELECT a.account_id, a.account_type, a.balance
        FROM accounts a
        JOIN customers c ON c.customer_id = a.customer_id
        WHERE c.full_name ILIKE %s
        """,
        (f"%{customer_name}%",),
    )
    return [{"account_id": r[0], "type": r[1], "balance": float(r[2])} for r in rows]


def get_spending_summary(customer_name: str, months: int = 3) -> list:
    """Get a customer's total spending per category over the last N months."""
    print(f"    get_spending_summary({customer_name}, {months})", file=sys.stderr)

    rows = run_query(
        """
        SELECT t.category, -SUM(t.amount) AS spent
        FROM transactions t
        JOIN accounts  a ON a.account_id  = t.account_id
        JOIN customers c ON c.customer_id = a.customer_id
        WHERE c.full_name ILIKE %s
          AND t.amount < 0
          AND t.created_at >= NOW() - make_interval(months => %s)
        GROUP BY t.category
        ORDER BY spent DESC
        """,
        (f"%{customer_name}%", months),
    )
    return [{"category": r[0], "spent": float(r[1])} for r in rows]

def ask_policy(question: str) -> str:
    """Answer questions about bank policies, fees and credit card terms using the bank's official documents."""
    print(f"    ask_policy({question})", file=sys.stderr)
    try:
        response = requests.post(POLICY_API_URL, json={"question": question}, timeout=60)
        response.raise_for_status()
        return response.json()["answer"]
    except requests.RequestException as error:
        return f"Policy service is unavailable: {error}"


if __name__ == "__main__":
    print(ask_policy("What happens if I pay late?"))
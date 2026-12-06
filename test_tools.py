import tools
from tools import get_balance, get_spending_summary, ask_policy


def test_lina_has_two_accounts():
    accounts = get_balance("lina")
    assert len(accounts) == 2


def test_unknown_customer_returns_nothing():
    assert get_balance("Nobody Here") == []


def test_sql_injection_is_blocked():
    assert get_balance("' OR 1=1 --") == []


def test_spending_is_positive():
    for row in get_spending_summary("ahmed", 6):
        assert row["spent"] > 0


def test_policy_service_down(monkeypatch):
    monkeypatch.setattr(tools, "POLICY_API_URL", "http://localhost:9999/ask")
    assert "unavailable" in ask_policy("any question")
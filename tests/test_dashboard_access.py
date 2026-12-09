from src.demo_access import ReadOnlyMCP


def test_empty_account(tmp_path):
    from contextlib import closing
    from src.demo_access import budget_rows
    from src.store import db
    from src.finance import reports

    with closing(db.connect(1971, tmp_path)) as conn:
        assert budget_rows(conn, "2019-10") == []
        assert reports.summary(conn, "2019-10-01", "2019-10-31")["total"]["net"] == 0


def test_allowlist():
    class Client:
        def tools_for_chat_template(self):
            return [{"function": {"name": n}} for n in ("get_summary", "set_budget")]

        def call(self, name, args):
            assert name == "get_summary"
            return {"ok": True}

    gate = ReadOnlyMCP(Client())
    assert len(gate.tools_for_chat_template()) == 1
    assert gate.call("get_summary", {})["ok"]

    for name in ("set_budget", "remember", "add_transaction", "unknown"):
        assert "error" in gate.call(name, {})


def test_budget_review(tmp_path):
    from contextlib import closing
    from datetime import date
    import pytest
    from src.demo_access import budget_defaults, budget_request, save_reviewed, split_limits
    from src.finance.budget import get_budget
    from src.store import db

    text = "Set a monthly budget of $1,000 for October 2019"
    assert budget_request(text) and not budget_request("What is my current budget?")
    assert budget_defaults(text, date.today()) == (date(2019, 10, 1), 1000)

    limits = split_limits(1000, ["dining", "groceries", "shopping"])
    with closing(db.connect(4, tmp_path)) as conn:
        old = get_budget(conn, "2019-10")

        with pytest.raises(ValueError):
            save_reviewed(conn, "2019-10", 999, limits, old)

        assert get_budget(conn, "2019-10") == old
        assert save_reviewed(conn, "2019-10", 1000, limits, old)["total"] == 1000

        with pytest.raises(ValueError):
            save_reviewed(conn, "2019-10", 1000, limits, old)

    with closing(db.connect(4, tmp_path)) as conn:
        assert get_budget(conn, "2019-10")["limits"] == limits

    with closing(db.connect(5, tmp_path)) as conn:
        assert not get_budget(conn, "2019-10")["limits"]

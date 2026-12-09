"""Local single-operator demo. Start with streamlit run dashboard.py."""

import sqlite3
from contextlib import closing
from importlib.util import find_spec

from html import escape

import streamlit as st
from src import config
from src.agent import open_user
from src.finance import budget, reports, savings
from src.finance.periods import month_bounds
from src.demo_model import get_model, model_options
from src.demo_workspace import DashboardAgent, assistant_settings, transactions, import_panel, goals_panel
from src.store import db
from src.demo_access import ReadOnlyMCP, budget_rows, budget_request, budget_defaults, split_limits, save_reviewed

st.set_page_config(page_title="Spending overview", page_icon=":material/account_balance_wallet:", layout="wide")


@st.cache_resource(scope="session", max_entries=1, on_release=lambda client: client.close(), show_spinner=False)
def session_client(account):
    return open_user(account, ingest=False)


users = sorted(int(p.stem[5:]) for p in config.STATEMENTS.glob("user_*.csv") if p.stem[5:].isdigit())
if not users:
    st.error("No demo statements found. Export the sample accounts first.")
    st.stop()

state = st.session_state
if "saved_month" in state:
    state["report_date"] = state.pop("saved_month")
state.setdefault("report_date", config.TODAY)

with st.sidebar:
    st.header("Workspace")
    user = st.selectbox("Sample account", users)
    st.caption("Local demo. Anyone using this page can select a sample account.")
    month_date = st.date_input("Reporting month", key="report_date")
    model = st.selectbox("Chat model", model_options())

state = st.session_state
if user not in state.get("initialized_accounts", set()):
    with closing(db.init_user(user)):
        pass
    state.initialized_accounts = state.get("initialized_accounts", set()) | {user}
use_memory, use_skills = assistant_settings(user)
account = (user, model, use_memory, use_skills)
if state.get("account") != account:
    state.account = account
    state.pop("statement_preview", None)
    state.history = []
    state.context = None
    state.pop("draft", None)
    state.pop("budget_review", None)

month = month_date.strftime("%Y-%m")
start, end = map(str, month_bounds(month))
with closing(db.connect(user)) as conn:
    summary = reports.summary(conn, start, end)
    stored_budget = budget.get_budget(conn, month)
    limits = budget_rows(conn, month)
    goals = savings.list_goals(conn)

if notice := state.pop("workspace_notice", None):
    st.success(notice)

show_chat = st.sidebar.toggle("Show assistant", value=True)
if show_chat:
    overview, chat = st.columns([3, 2], gap="large")
else:
    overview = st.container()

with overview:
    st.title("Spending overview")
    st.caption(f"{month_date:%B %Y} | Account {user} | USD")

    cards = []
    for label, field in [("Net spending", "net"), ("Purchases", "spent"), ("Refunds", "refunds")]:
        amount = summary["total"][field]
        cards.append(f"<div class='finance-card'><span>{label}</span><strong>${amount:,.2f}</strong></div>")

    st.html("""<style>
    .finance-cards {display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,15rem),1fr));gap:.75rem}
    .finance-card {border:1px solid color-mix(in srgb,currentColor 22%,transparent);border-radius:.7rem;padding:1rem}
    .finance-card strong {display:block;font-size:clamp(1.25rem,3vw,2rem);line-height:1.3;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
    </style><div class="finance-cards">""" + "".join(cards) + "</div>")

    spending, plans, ledger, imports = st.tabs(["Spending", "Budget & goals", "Transactions", "Import statement"])

    with ledger:
        transactions(user, start, end)

    with imports:
        import_panel(user)

    with spending:
        st.subheader("Purchases by category")
        rows = [{"Category": r["category"].replace("_", " ").capitalize(), "Purchases (USD)": r["spent"]} for r in summary["by_category"] if r["spent"] > 0]

        if rows:
            # Labels occupy their own line so narrow screens keep the full category name.
            maximum = max(r["Purchases (USD)"] for r in rows)

            bars = []
            for row in sorted(rows, key=lambda r: -r["Purchases (USD)"]):
                amount = row["Purchases (USD)"]
                bars.append(f"<li><div>{escape(row['Category'])}<b>${amount:,.2f}</b></div>" f"<i aria-hidden='true' style='width:{100 * amount / maximum:.3f}%'></i></li>")

            st.caption("Category")
            st.html("""<style>
    .finance-bars {list-style:none;padding:0;margin:0}
    .finance-bars li {margin:0 0 .65rem}
    .finance-bars li div {display:flex;justify-content:space-between;gap:.25rem 1rem;flex-wrap:wrap;overflow-wrap:anywhere}
    .finance-bars b {font-weight:500;font-variant-numeric:tabular-nums}
    .finance-bars i {display:block;height:.5rem;border-radius:.2rem;background:#188478;margin-top:.18rem}
    </style><ul class="finance-bars">""" + "".join(bars) + "</ul>")

            with st.expander("View amounts"):
                st.dataframe(rows, hide_index=True)
        else:
            st.info("No purchases this month. For a new account, open Import statement to load its sample data.")

    with plans:
        st.subheader("Monthly budget")

        if limits:
            st.write(f"Saved monthly limit: ${stored_budget['total']:,.2f}")
            st.dataframe(
                [
                    {"Category": r["category"].replace("_", " ").capitalize(), "Spent (USD)": r["spent"], "Limit (USD)": r["limit"], "Status": r["status"].replace("_", " ").capitalize()}
                    for r in limits
                ],
                hide_index=True,
            )
        else:
            st.caption("This account has no budget for the selected month.")

        st.subheader("Savings goals")
        for goal in goals:
            with st.container(border=True):
                st.write(goal["goal"])
                st.progress(min(1.0, max(0.0, goal["progress_pct"] / 100)), text=f"${goal['saved']:,.2f} of ${goal['target']:,.2f} | Due {goal['deadline']}")

        if not goals:
            st.caption("No savings goals for this account.")
        goals_panel(user, goals)


def start_budget(text):
    from uuid import uuid4

    target, amount = budget_defaults(text, month_date)
    state.budget_review = dict(id=uuid4().hex, target=target, amount=amount)


def budget_editor():
    draft = state.budget_review
    key = draft["id"]
    st.subheader("Review monthly budget")

    if "previous" not in draft:
        st.caption("Enter the spending limit in USD. If your figure is income, decide how much you want to spend first.")

        with st.form(key + "_setup"):
            target = st.date_input("Budget month (any day)", draft["target"])
            total = st.number_input("Monthly spending limit (USD)", min_value=0.0, max_value=1e9, value=draft["amount"], step=0.01)
            categories = st.multiselect("Categories", config.CATEGORIES, default=["groceries", "dining"])

            if st.form_submit_button("Preview limits"):
                if not categories or total <= 0:
                    st.error("Enter a positive limit and select at least one category.")
                else:
                    period = target.strftime("%Y-%m")
                    with closing(db.connect(user)) as conn:
                        previous = budget.get_budget(conn, period)
                    draft.update(target=target, period=period, amount=total, previous=previous, limits=split_limits(total, categories))
                    st.rerun()
    else:
        previous = draft["previous"]
        st.write(f"Account {user} | {draft['period']} | Spending limit ${draft['amount']:,.2f}")

        if previous["limits"]:
            st.warning("Confirming replaces the entire budget for this month.")
            st.dataframe([{"Current category": c, "Current USD": v} for c, v in previous["limits"].items()], hide_index=True)

        st.caption("Edit the equal starting split. The limits must add up to the monthly total.")
        with st.form(key + "_review"):
            edited = {c: st.number_input(c.replace("_", " ").capitalize(), min_value=0.0, max_value=1e9, value=v, step=0.01) for c, v in draft["limits"].items()}

            if st.form_submit_button("Confirm budget", type="primary"):
                try:
                    with closing(db.connect(user)) as conn:
                        saved = save_reviewed(conn, draft["period"], draft["amount"], edited, previous)
                except (ValueError, sqlite3.Error) as exc:
                    st.error(str(exc))
                else:
                    state.history.append(("assistant", f"Saved ${saved['total']:,.2f} for {saved['month']}."))
                    state.saved_month = draft["target"]
                    state.pop("budget_review")
                    st.rerun()

    if st.button("Cancel budget draft", key=key + "_cancel"):
        state.pop("budget_review")
        state.history.append(("assistant", "Draft cancelled. The saved budget is unchanged."))
        st.rerun()


@st.fragment
def open_assistant():
    st.caption(f"Budget changes require confirmation. Reference date {config.TODAY}. Include the period in your question.")
    conversation = st.container(height=360)

    for role, content in state.history:
        with conversation.chat_message(role):
            st.write(content)

    if "budget_review" in state:
        budget_editor()
        return

    if st.button("Prepare monthly budget"):
        start_budget("")
        st.rerun()

    if prompt := st.chat_input("Ask about your finances"):
        with conversation.chat_message("user"):
            st.write(prompt)

        if budget_request(prompt):
            state.history.extend([("user", prompt), ("assistant", "Review the spending limit and month below. Nothing has been saved.")])
            start_budget(prompt)
            st.rerun()
        status = st.empty()
        status.info("Opening the finance tools...")

        def show_progress(event, *details):
            if event == "tool":
                status.info("Tool result received. Preparing your answer...")
            elif event == "verifier":
                status.info("Checking the figures...")

        try:
            client = session_client(user)
            agent = DashboardAgent(get_model(model), ReadOnlyMCP(client), user, use_memory=use_memory, use_skills=use_skills, log=show_progress, confirm=lambda *_: False)

            if state.context:
                agent.messages = [agent.messages[0], *state.context[1:]]
            instruction = "Dashboard chat tools are read-only. Never claim to have saved a budget. For changes use Prepare monthly budget."

            if instruction not in agent.messages[0]["content"]:
                agent.messages[0] = dict(agent.messages[0], content=agent.messages[0]["content"] + "\n" + instruction)

            status.info("Waiting for the local model...")
            answer = agent.chat(prompt).answer
            state.context = agent.messages
            state.history.extend([("user", prompt), ("assistant", answer)])
        except Exception as exc:
            st.error(f"Assistant unavailable. Check the model backend and MCP ({type(exc).__name__}).")
        else:
            with conversation.chat_message("assistant"):
                st.write(answer)
        finally:
            status.empty()


@st.dialog("Record an expense")
def open_recorder():
    from src.voice import voice_panel

    voice_panel(user, model, session_client, in_dialog=True)


if show_chat:
    with chat:
        st.subheader("Account assistant")
        open_assistant()

with st.sidebar:
    if find_spec("src.voice") is not None and st.button("Record expense", icon=":material/mic:"):
        open_recorder()

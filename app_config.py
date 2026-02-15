from typing import Any, Dict


def _format_accounts(accounts: Dict[str, float]) -> str:
    if not accounts:
        return "- Accounts: (none provided)"
    lines = ["- Accounts:"]
    for name, value in sorted(accounts.items()):
        lines.append(f"  - {name}: ${value:,.2f}")
    return "\n".join(lines)


def _format_list_block(title: str, items: list[str]) -> str:
    if not items:
        return f"- {title}: (none)"
    lines = [f"- {title}:"]
    for item in items:
        lines.append(f"  - {item}")
    return "\n".join(lines)


def _build_prompt(user_query: str, financial_data: Dict[str, Any]) -> str:
    income = float(financial_data.get("income_monthly", 0) or 0)
    expenses = float(financial_data.get("expenses_monthly", 0) or 0)
    surplus = income - expenses

    return (
        "You are a practical personal finance assistant. "
        "Keep answers concise, specific, and action-focused.\n"
        "Do not give legal or tax-professional advice.\n\n"
        "Personal Financial Context:\n"
        f"- Cash: ${float(financial_data.get('cash', 0) or 0):,.2f}\n"
        f"- Investments: ${float(financial_data.get('investments', 0) or 0):,.2f}\n"
        f"- Debt: ${float(financial_data.get('debt', 0) or 0):,.2f}\n"
        f"- Monthly Income: ${income:,.2f}\n"
        f"- Monthly Expenses: ${expenses:,.2f}\n"
        f"- Monthly Surplus: ${surplus:,.2f}\n"
        f"{_format_accounts(financial_data.get('accounts', {}))}\n"
        f"{_format_list_block('Goals', financial_data.get('goals', []))}\n"
        f"{_format_list_block('Constraints', financial_data.get('constraints', []))}\n"
        f"- Notes: {financial_data.get('notes', '') or '(none)'}\n\n"
        f"User Question: {user_query}"
    )


def ask_financial_ai(user_query: str, financial_data: Dict[str, Any]) -> str:
    from ai_router import chat

    return chat(_build_prompt(user_query, financial_data))

import json
import os
from pathlib import Path
from typing import Any, Dict

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass


DEFAULT_CONTEXT_FILE = "personal_context.json"


def _env_float(name: str, fallback: float) -> float:
    raw = os.getenv(name, "").strip()
    if not raw:
        return fallback
    try:
        return float(raw)
    except ValueError:
        return fallback


def _load_personal_context_file() -> Dict[str, Any]:
    path = Path(os.getenv("PERSONAL_CONTEXT_FILE", DEFAULT_CONTEXT_FILE)).expanduser()
    if not path.exists():
        return {}

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


def _as_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def _as_dict_number(value: Any) -> Dict[str, float]:
    if not isinstance(value, dict):
        return {}

    out: Dict[str, float] = {}
    for key, item in value.items():
        try:
            out[str(key)] = float(item)
        except Exception:
            continue
    return out


def get_financial_snapshot() -> Dict[str, Any]:
    """
    Build a personal financial snapshot from:
    1) personal_context.json (or PERSONAL_CONTEXT_FILE)
    2) FIN_* env vars (override file values)
    """
    ctx = _load_personal_context_file()

    cash = _env_float("FIN_CASH", float(ctx.get("cash", 0) or 0))
    investments = _env_float("FIN_INVESTMENTS", float(ctx.get("investments", 0) or 0))
    debt = _env_float("FIN_DEBT", float(ctx.get("debt", 0) or 0))
    income_monthly = _env_float("FIN_INCOME_MONTHLY", float(ctx.get("income_monthly", 0) or 0))
    expenses_monthly = _env_float(
        "FIN_EXPENSES_MONTHLY", float(ctx.get("expenses_monthly", 0) or 0)
    )

    goals = _as_list(ctx.get("goals"))
    constraints = _as_list(ctx.get("constraints"))
    notes = str(ctx.get("notes", "")).strip()
    accounts = _as_dict_number(ctx.get("accounts"))

    return {
        "cash": cash,
        "investments": investments,
        "debt": debt,
        "income_monthly": income_monthly,
        "expenses_monthly": expenses_monthly,
        "goals": goals,
        "constraints": constraints,
        "notes": notes,
        "accounts": accounts,
    }

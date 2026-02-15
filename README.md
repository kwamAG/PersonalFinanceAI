# PersonalFinanceAI

Simple shared Telegram finance agent for you and your wife.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements
cp .env.example .env
cp personal_context.example.json personal_context.json
```

Set `.env`:

- `TELEGRAM_BOT_TOKEN` from BotFather
- `AUTHORIZED_USER_IDS` with both Telegram IDs: `123456789,987654321`
- `GEMINI_API_KEY`
- Optional: `AI_PROVIDER=gemini_then_ollama`, `LOG_LEVEL=INFO`

Update `personal_context.json` with your real debts, goals, and income.

## Run

```bash
source .venv/bin/activate
python3 telegram_bot.py
```

Use `/whoami` in Telegram to get each person's ID.

## Does This Machine Need To Stay On?

Yes. The bot only works while this machine is on and `telegram_bot.py` is running.

For always-on behavior on this machine:

1. Keep machine powered on and connected to internet.
2. Run bot in a persistent session (`tmux`/`screen`) or a `systemd` service.

Example with `tmux`:

```bash
tmux new -s financebot
source .venv/bin/activate
python3 telegram_bot.py
```

Detach: `Ctrl+B` then `D`.
Reattach: `tmux attach -t financebot`.

## Privacy

- `.env` and `personal_context.json` stay local and should never be committed.

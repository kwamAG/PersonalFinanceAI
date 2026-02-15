from app_config import ask_financial_ai
from data_bridge import get_financial_snapshot


def main() -> None:
    print("--- Private Financial AI Loaded ---")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except EOFError:
            print("\nSession ended.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            break

        data = get_financial_snapshot()
        answer = ask_financial_ai(user_input, data)
        print(f"\nAI Advisor: {answer}\n")


if __name__ == "__main__":
    main()

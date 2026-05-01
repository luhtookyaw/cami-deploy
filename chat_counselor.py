import argparse

from dotenv import load_dotenv

load_dotenv()

from agents import CAMI  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with the CAMI counselor without running an API server.")
    parser.add_argument("--goal", required=True, help="The desired behavior-change goal.")
    parser.add_argument("--behavior", required=True, help="The current client behavior.")
    parser.add_argument("--model", default="gpt-4o", help="OpenAI model to use.")
    args = parser.parse_args()

    counselor = CAMI(goal=args.goal, behavior=args.behavior, model=args.model)

    print("Counselor: Hello. How are you?")
    while True:
        user_input = input("Client: ").strip()
        if user_input.lower() in {"exit", "quit"}:
            break
        if not user_input:
            continue

        counselor.receive(f"Client: {user_input}")
        response = counselor.reply()
        print(response)


if __name__ == "__main__":
    main()

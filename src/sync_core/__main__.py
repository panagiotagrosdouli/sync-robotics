"""Run the SYNC Core command-line prototype."""

from .assistant import SyncAssistant


def main() -> None:
    assistant = SyncAssistant()
    print("SYNC Core prototype. Type 'stop' to stop actions, 'restart' to resume, or 'exit' to quit.")

    while True:
        try:
            text = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return

        if text.strip().lower() in {"exit", "quit", "έξοδος"}:
            print("Goodbye.")
            return

        print(assistant.handle(text))


if __name__ == "__main__":
    main()

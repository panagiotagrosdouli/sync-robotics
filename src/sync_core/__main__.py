"""Run the SYNC Core command-line prototype."""

from .assistant import SyncAssistant


def main() -> None:
    assistant = SyncAssistant()
    print("SYNC Core prototype. Type 'stop' to stop. Press Ctrl+C to exit.")

    while assistant.active:
        try:
            text = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            return

        print(assistant.handle(text))

    print("Prototype stopped.")


if __name__ == "__main__":
    main()

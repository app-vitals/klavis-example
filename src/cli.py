#!/usr/bin/env python3
"""
Basic CLI with echo functionality using prompt_toolkit and rich.
Phase 1: Foundation - Simple interactive CLI that echoes user input.
"""

from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import InMemoryHistory
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def print_welcome():
    """Display welcome message with rich formatting."""
    welcome_text = Text("GitHub Assistant CLI", style="bold blue")
    subtitle = Text("Phase 1: Echo Mode - Type 'quit' or 'exit' to leave", style="dim")

    panel = Panel.fit(
        Text.from_markup(f"{welcome_text}\n{subtitle}"),
        border_style="cyan",
        padding=(1, 2),
    )
    console.print(panel)
    console.print()


def print_response(message: str):
    """Print echo response with rich formatting."""
    response_text = Text("Echo: ", style="bold green")
    response_text.append(message, style="white")
    console.print(response_text)
    console.print()


def print_goodbye():
    """Display goodbye message."""
    goodbye_text = Text(
        "Goodbye! Thanks for using GitHub Assistant CLI", style="bold yellow"
    )
    console.print()
    console.print(Panel.fit(goodbye_text, border_style="yellow"))


def main():
    """Main CLI loop with echo functionality."""
    print_welcome()

    # Create prompt session with history
    session = PromptSession(history=InMemoryHistory())

    while True:
        try:
            # Get user input with styled prompt
            user_input = session.prompt(
                HTML("<ansigreen>You</ansigreen> <ansigray>:</ansigray> "),
                multiline=False,
            )

            # Handle exit commands
            if user_input.lower() in ["quit", "exit", "q"]:
                print_goodbye()
                break

            # Handle empty input
            if not user_input.strip():
                continue

            # Echo the input back with formatting
            print_response(user_input)

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            console.print("\n[dim]Use 'quit' or 'exit' to leave[/dim]")
            continue
        except EOFError:
            # Handle Ctrl+D
            print_goodbye()
            break


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
GitHub Assistant CLI with AI-powered responses.
Phase 2: OpenAI Integration - Interactive CLI with AI assistant.
"""

import sys

from prompt_toolkit import PromptSession
from prompt_toolkit.formatted_text import HTML
from prompt_toolkit.history import InMemoryHistory
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.text import Text

from .agent import Agent
from .config import Config

console = Console()


def print_welcome(tools_available: bool = False, tool_count: int = 0):
    """Display welcome message with rich formatting."""
    welcome_text = Text("GitHub Assistant CLI", style="bold blue")

    if tools_available:
        subtitle = Text(
            f"Phase 3: GitHub Tools - {tool_count} tools available!", style="dim green"
        )
    else:
        subtitle = Text("Phase 2: AI-Powered - Ask me about GitHub!", style="dim")

    panel = Panel.fit(
        Text.from_markup(f"{welcome_text}\n{subtitle}"),
        border_style="cyan",
        padding=(1, 2),
    )
    console.print(panel)
    console.print()


def print_goodbye():
    """Display goodbye message."""
    goodbye_text = Text(
        "Goodbye! Thanks for using GitHub Assistant CLI", style="bold yellow"
    )
    console.print()
    console.print(Panel.fit(goodbye_text, border_style="yellow"))


def print_streaming_response(agent: Agent, user_input: str):
    """Print streaming AI response."""
    console.print(Text("Assistant:", style="bold green"))

    # Collect the full response for markdown rendering
    full_response = ""
    with console.status("[dim]Thinking...[/dim]", spinner="dots"):
        for chunk in agent.get_streaming_response(user_input):
            full_response += chunk

    # Render the complete response as markdown
    console.print(Markdown(full_response))
    console.print()


def main():
    """Main CLI loop with AI functionality."""
    # Load configuration
    try:
        config = Config.from_env()
        if not config.openai_api_key:
            console.print(
                "[red]Error: OPENAI_API_KEY not found in environment variables.[/red]"
            )
            console.print("Please create a .env file with your OpenAI API key.")
            sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error loading configuration: {e}[/red]")
        sys.exit(1)

    # Initialize agent
    try:
        agent = Agent(config)
    except Exception as e:
        console.print(f"[red]Error initializing OpenAI agent: {e}[/red]")
        sys.exit(1)

    print_welcome(
        tools_available=bool(agent.github_tools), tool_count=len(agent.github_tools)
    )

    # Check GitHub authentication status
    if agent.tools and agent.github_tools:
        auth_status = agent.tools.check_authentication()
        if auth_status:
            console.print("[green]✓ GitHub authentication active[/green]")
        else:
            console.print("[yellow]⚠ GitHub authentication may be needed[/yellow]")
            console.print("[dim]Complete the OAuth flow to use GitHub tools[/dim]")
        console.print()

    # Create prompt session with history
    session = PromptSession(history=InMemoryHistory())

    while True:
        try:
            # Get user input with styled prompt
            user_input = session.prompt(
                HTML("<ansigreen>You</ansigreen> <ansigray>›</ansigray> "),
                multiline=False,
            )

            # Handle exit commands
            if user_input.lower() in ["quit", "exit", "q"]:
                print_goodbye()
                break

            # Handle empty input
            if not user_input.strip():
                continue

            # Handle special commands
            if user_input.lower() == "clear":
                agent.clear_history()
                console.print("[dim]Conversation history cleared.[/dim]\n")
                continue

            # Get AI response with streaming
            try:
                print_streaming_response(agent, user_input)
            except Exception as e:
                console.print(f"[red]Error getting AI response: {e}[/red]\n")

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

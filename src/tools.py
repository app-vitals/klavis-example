"""Klavis integration for GitHub tools."""

import json
import os
import webbrowser
from typing import Any, Dict, List, Optional

from klavis import Klavis
from rich.console import Console

from .config import Config

console = Console()


class KlavisTools:
    """Manage Klavis MCP server and GitHub tools."""

    def __init__(self, config: Config):
        """Initialize Klavis client and GitHub server."""
        self.config = config
        self.klavis_client: Optional[Klavis] = None
        self.server_url: Optional[str] = None
        self.tools: List[Dict[str, Any]] = []
        self.connections_file = ".klavis/connections.json"

        # Initialize Klavis client if API key is provided
        if config.klavis_api_key:
            try:
                self.klavis_client = Klavis(api_key=config.klavis_api_key)
            except Exception:
                pass

        # Load or create server URL
        self.server_url = self._get_or_create_server_url()

    def _load_connections(self) -> Dict[str, Any]:
        """Load connections from JSON file."""
        if not os.path.exists(self.connections_file):
            return {}

        try:
            with open(self.connections_file, "r") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_connections(self, connections: Dict[str, Any]):
        """Save connections to JSON file."""
        os.makedirs(os.path.dirname(self.connections_file), exist_ok=True)
        try:
            with open(self.connections_file, "w") as f:
                json.dump(connections, f, indent=2)
        except Exception:
            pass

    def _get_or_create_server_url(self) -> Optional[str]:
        """Get existing server URL or create a new one."""
        # Check stored connections
        connections = self._load_connections()
        if "github_server_url" in connections:
            return connections["github_server_url"]

        # Create new server if we have a Klavis client
        if self.klavis_client:
            return self._create_new_server()

        return None

    def _create_new_server(self) -> Optional[str]:
        """Create a new GitHub server instance and store the URL."""
        try:
            from klavis.types import McpServerName

            console.print("[yellow]Creating new GitHub server for OAuth...[/yellow]")

            server = self.klavis_client.mcp_server.create_server_instance(
                server_name=McpServerName.GITHUB,
                user_id="github-cli-user",
                platform_name="github-cli",
            )

            server_url = server.server_url

            # Save the server URL
            connections = self._load_connections()
            connections["github_server_url"] = server_url
            self._save_connections(connections)

            console.print("[green]✓ GitHub server created and saved[/green]")

            # Handle OAuth authentication
            if hasattr(server, "oauth_url") and server.oauth_url:
                console.print("[cyan]Opening GitHub OAuth in your browser...[/cyan]")
                console.print(f"[dim]OAuth URL: {server.oauth_url}[/dim]")

                try:
                    webbrowser.open(server.oauth_url)
                    console.print(
                        "[green]✓ Browser opened for GitHub authentication[/green]"
                    )
                    console.print(
                        "[yellow]Please complete the GitHub OAuth flow in your browser[/yellow]"
                    )
                    console.print(
                        "[dim]Once authenticated, you can use GitHub tools in the CLI[/dim]"
                    )
                except Exception as e:
                    console.print(f"[red]Failed to open browser: {e}[/red]")
                    console.print(
                        f"[yellow]Please manually open: {server.oauth_url}[/yellow]"
                    )
            else:
                console.print(
                    "[dim]No OAuth URL found - authentication may be handled differently[/dim]"
                )

            return server_url

        except Exception as e:
            console.print(f"[red]Failed to create server: {e}[/red]")
            return None

    def check_authentication(self) -> bool:
        """Check if GitHub authentication is working."""
        if not self.klavis_client or not self.server_url:
            return False

        try:
            # Try to call the github_get_me tool to check authentication
            from klavis.types import ToolFormat

            # Check if we can call tools (this will fail if not authenticated)
            tools_response = self.klavis_client.mcp_server.list_tools(
                server_url=self.server_url, format=ToolFormat.OPENAI
            )

            # If we can get tools, we're likely authenticated
            # In a real implementation, you might want to try calling github_get_me
            return bool(tools_response and hasattr(tools_response, "tools"))

        except Exception:
            return False

    def discover_tools(self) -> List[Dict[str, Any]]:
        """Discover available tools from the GitHub MCP server."""
        if not self.klavis_client or not self.server_url:
            return []

        try:
            from klavis.types import ToolFormat

            tools_response = self.klavis_client.mcp_server.list_tools(
                server_url=self.server_url, format=ToolFormat.OPENAI
            )

            if hasattr(tools_response, "tools") and tools_response.tools:
                self.tools = tools_response.tools

            return self.tools

        except Exception:
            return []

    def get_tools_for_openai(self) -> List[Dict[str, Any]]:
        """Get tools formatted for OpenAI function calling."""
        return self.tools

    def execute_tool(self, tool_name: str, tool_args: Dict[str, Any]) -> str:
        """Execute a tool via Klavis MCP server."""
        if not self.klavis_client or not self.server_url:
            return "Error: Klavis client or server not available"

        try:
            result = self.klavis_client.mcp_server.call_tools(
                server_url=self.server_url, tool_name=tool_name, tool_args=tool_args
            )

            return str(result)

        except Exception as e:
            return f"Tool execution failed: {str(e)}"

"""Klavis integration for GitHub tools."""

from typing import Any, Dict, List, Optional

from klavis import Klavis

from .config import Config


class KlavisTools:
    """Manage Klavis MCP server and GitHub tools."""

    def __init__(self, config: Config):
        """Initialize Klavis client and GitHub server."""
        self.config = config
        self.klavis_client: Optional[Klavis] = None
        self.server_url: Optional[str] = None
        self.tools: List[Dict[str, Any]] = []

        # Use provided server URL
        self.server_url = config.klavis_github_server_url

        # Initialize Klavis client if API key is provided
        if config.klavis_api_key:
            try:
                self.klavis_client = Klavis(api_key=config.klavis_api_key)
            except Exception:
                pass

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

# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Core Operations
```bash
# Install dependencies
uv sync

# Run the CLI application
uv run python run.py

# Code quality
uv run ruff check .      # Lint code
uv run ruff format .     # Format code
```

### Environment Setup
```bash
# Copy environment template and add API keys
cp .env.example .env
# Edit .env to add:
# OPENAI_API_KEY=your_openai_api_key_here
# KLAVIS_API_KEY=your_klavis_api_key_here
```

## Architecture Overview

This is an AI-powered GitHub CLI assistant that combines OpenAI's function calling with Klavis MCP (Model Context Protocol) for GitHub API access.

### Core Data Flow
```
User Input → CLI (prompt_toolkit) → Agent (OpenAI) → Tools (Klavis MCP) → GitHub API
     ↓
Rich Terminal Output ← Streaming Response ← Tool Results ← OAuth Authentication
```

### Key Components

**Agent (src/agent.py)**
- Manages OpenAI GPT-4 conversation with function calling
- Implements tool execution loop: detects tool calls → executes via Klavis → processes results → generates final response
- Handles streaming responses while maintaining conversation context
- Critical method: `get_streaming_response()` orchestrates the entire tool execution workflow

**KlavisTools (src/tools.py)**
- Manages Klavis MCP client and GitHub server instances
- Handles OAuth flow: creates server → extracts oauth_url → opens browser → stores connection
- Persists server URLs in `.klavis/connections.json` for reuse
- Key methods: `discover_tools()` (gets 32 GitHub tools), `execute_tool()` (calls GitHub API via Klavis)

**CLI (src/cli.py)**
- Interactive terminal interface using prompt_toolkit and rich
- Orchestrates startup: config loading → agent initialization → tool discovery → authentication check
- Provides streaming UI feedback during tool execution (shows "🔧 Calling tool_name...")

**Config (src/config.py)**
- Pydantic-based configuration from environment variables
- Required: OPENAI_API_KEY, KLAVIS_API_KEY
- Handles missing .env gracefully with clear error messages

### Critical Implementation Details

**OAuth Persistence**: The `.klavis/connections.json` file stores GitHub server URLs to avoid recreating servers on every run. This file is gitignored and auto-created.

**Tool Execution Flow**: 
1. OpenAI decides to call a function
2. Agent adds tool call to message history
3. Each tool executed via `klavis_client.mcp_server.call_tools()`
4. Results added as "tool" role messages
5. OpenAI generates final response based on tool results

**Streaming with Tools**: Uses non-streaming for initial tool calls, then streaming for final response to maintain real-time feedback while handling complex tool workflows.

**Error Handling**: Each component has fallbacks - missing APIs keys show helpful messages, failed tool calls return error strings, OAuth failures provide manual URLs.

## Key Files to Understand

- `src/agent.py:88-145` - Core tool execution loop in `get_streaming_response()`
- `src/tools.py:70-112` - OAuth server creation with browser opening
- `src/tools.py:169-184` - Tool execution via Klavis MCP
- `src/cli.py:89-101` - Agent initialization and authentication status display

## Development Notes

- Uses uv for dependency management (no pip/poetry)
- All tools are discovered dynamically from Klavis GitHub MCP server (32 total)
- Function calling schemas are provided by Klavis in OpenAI format
- OAuth tokens are managed entirely by Klavis infrastructure
- Rich terminal formatting requires specific import patterns for panels and markdown
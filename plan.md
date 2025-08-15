# Klavis GitHub CLI Project Plan

## Project Overview
Build an interactive Python CLI with an AI agent that can connect to GitHub and answer questions about your account using the Klavis SDK for seamless GitHub API integration and OAuth handling.

## Technical Stack
- **Language**: Python 3.11+
- **Package Manager**: uv
- **AI**: OpenAI GPT-4 (function calling)
- **GitHub Integration**: Klavis SDK (MCP server for GitHub)
- **CLI**: prompt_toolkit for rich interactive experience
- **Configuration**: python-dotenv + Pydantic models
- **Testing**: pytest with mocking
- **Code Quality**: ruff (linting + formatting)

## Architecture

```
┌──────────────────────────┐
│     CLI Interface        │
│   (prompt_toolkit)       │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│      Agent Layer         │
│  (OpenAI + Functions)    │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│   Klavis Integration     │
│   (MCP Client + Tools)   │
└────────────┬─────────────┘
             │
┌────────────▼─────────────┐
│     GitHub API           │
│  (via Klavis Server)     │
└──────────────────────────┘
```

---

## Phase 1: Basic CLI Foundation (Day 1)

### 1.1 Project Initialization
- [ ] Initialize Python project with uv
- [ ] Create minimal project structure:
  ```
  klavis-example/
  ├── src/
  │   ├── __init__.py
  │   └── cli.py           # CLI entry point
  ├── .env.example
  ├── pyproject.toml
  ├── README.md
  └── .gitignore
  ```

### 1.2 Initial Dependencies
- [ ] Add minimal dependencies:
  - `prompt_toolkit` - Interactive CLI
  - `rich` - Terminal formatting
- [ ] Add dev dependencies:
  - `ruff` - Linting/formatting

### 1.3 Echo CLI Implementation
- [ ] Create basic CLI loop with prompt_toolkit
- [ ] Implement echo functionality (user input → echo back)
- [ ] Add exit/quit commands
- [ ] Style output with rich (colors, formatting)
- [ ] Test the basic interaction loop

---

## Phase 2: OpenAI Agent Integration (Day 1-2)

### 2.1 OpenAI Setup
- [ ] Add OpenAI dependency
- [ ] Add python-dotenv for environment management
- [ ] Create `.env` file with OPENAI_API_KEY
- [ ] Update project structure:
  ```
  src/
  ├── __init__.py
  ├── cli.py
  ├── agent.py          # OpenAI agent logic
  └── config.py         # Configuration management
  ```

### 2.2 Basic Agent Implementation
- [ ] Create Pydantic config model for settings
- [ ] Initialize OpenAI client
- [ ] Replace echo with OpenAI chat completion
- [ ] Implement basic conversation flow
- [ ] Add error handling for API failures

### 2.3 Agent Enhancement
- [ ] Add conversation history/context
- [ ] Implement streaming responses
- [ ] Create system prompt for GitHub assistant persona
- [ ] Add response formatting with rich
- [ ] Test various query types

---

## Phase 3: Klavis & GitHub Tools (Day 2-3)

### 3.1 Klavis Integration Setup
- [ ] Add Klavis SDK dependency
- [ ] Add KLAVIS_API_KEY to .env
- [ ] Update project structure:
  ```
  src/
  ├── __init__.py
  ├── cli.py
  ├── agent.py
  ├── config.py
  └── tools.py          # Klavis tools integration
  ```

### 3.2 GitHub MCP Server Connection
- [ ] Initialize Klavis client
- [ ] Create GitHub MCP server instance
- [ ] Implement OAuth flow for GitHub authentication
- [ ] Store and manage OAuth tokens
- [ ] Test connection and authentication

### 3.3 Function Calling Implementation
- [ ] Discover available GitHub tools from Klavis
- [ ] Convert Klavis tools to OpenAI function schemas
- [ ] Update agent to use function calling
- [ ] Implement tool execution logic
- [ ] Parse and format tool responses

### 3.4 Core GitHub Operations
- [ ] Test and implement key operations:
  - Get authenticated user info
  - List user repositories
  - Get repository details
  - Search repositories
  - Get repository stats
- [ ] Add error handling for tool failures
- [ ] Format GitHub data with rich tables

---

## Phase 4: Enhanced CLI Experience (Day 3-4)

### 4.1 Rich Interactive Features
- [ ] Add command history with arrow keys
- [ ] Implement auto-completion for common queries
- [ ] Add multi-line input support
- [ ] Create help command with examples

### 4.2 Advanced Output Formatting
- [ ] Format GitHub data as tables (using rich)
- [ ] Add markdown rendering for README content
- [ ] Implement JSON pretty-printing option
- [ ] Create progress indicators for long operations
- [ ] Add color coding for different data types

### 4.3 Complex Query Handling
- [ ] Implement compound queries:
  - "What's my most starred Python repository?"
  - "Show me recent issues across all repos"
  - "List PRs waiting for my review"
- [ ] Enable multi-step tool chaining
- [ ] Add query optimization for fewer API calls

---

## Phase 5: Polish & Advanced Features (Day 4-5)

### 5.1 Performance Optimization
- [ ] Implement response caching
- [ ] Add rate limiting handling
- [ ] Optimize tool call batching
- [ ] Add timeout handling

### 5.2 User Experience Enhancements
- [ ] Add query suggestions
- [ ] Create shortcuts for common operations
- [ ] Add export functionality (JSON, CSV)
- [ ] Implement configuration file for preferences

### 5.3 Error Handling & Resilience
- [ ] Add comprehensive error messages
- [ ] Implement retry logic with backoff
- [ ] Create fallback responses
- [ ] Add debug mode for troubleshooting

---

## Phase 6: Testing & Documentation (Day 5-6)

### 6.1 Testing
- [ ] Add pytest and pytest-asyncio
- [ ] Write unit tests for core functions
- [ ] Test CLI interaction flow
- [ ] Mock OpenAI and Klavis responses
- [ ] Test error handling scenarios

### 6.2 Code Quality
- [ ] Setup ruff configuration
- [ ] Add type hints with Pydantic
- [ ] Create docstrings for main functions
- [ ] Run linting and fix issues

### 6.3 Documentation
- [ ] Write comprehensive README
- [ ] Create user guide with examples
- [ ] Document environment setup
- [ ] Add troubleshooting section
- [ ] Create demo GIF/video

---

## Success Metrics

### Core Functionality
- ✓ User can authenticate with GitHub via OAuth
- ✓ Agent answers basic queries ("How many repos do I have?")
- ✓ Agent handles complex queries requiring multiple API calls
- ✓ CLI provides smooth interactive experience

### Performance Targets
- Response time < 2 seconds for simple queries
- OAuth flow completes in < 10 seconds
- Can handle 100+ repositories efficiently
- Graceful handling of rate limits

### User Experience
- Clear error messages with suggested fixes
- Helpful command suggestions
- Rich formatting for better readability
- Persistent session state

---

## Example Queries to Support

### Basic
- "How many repositories do I have?"
- "What's my most recent commit?"
- "List my public repositories"

### Intermediate
- "Show me all Python repositories with more than 10 stars"
- "What issues are assigned to me?"
- "List my pending pull requests"

### Advanced
- "Which of my repos has the most contributors?"
- "Show me commit activity for the last week"
- "Find repositories that haven't been updated in 6 months"

---

## Resources

- **Klavis Documentation**: https://docs.klavis.ai/documentation/introduction
- **MCP Protocol Spec**: https://modelcontextprotocol.io/
- **OpenAI Function Calling**: https://platform.openai.com/docs/guides/function-calling
- **GitHub API Reference**: https://docs.github.com/en/rest

---

## Risk Mitigation

### Technical Risks
- **API Rate Limiting**: Implement caching and request batching
- **OAuth Complexity**: Use Klavis's built-in OAuth handling
- **Tool Discovery**: Cache available tools at startup

### Security Considerations
- Store tokens securely (keyring/encrypted file)
- Never log sensitive information
- Validate all user inputs
- Use environment variables for secrets

---

## Timeline Summary

- **Phase 1**: Basic CLI (Day 1) - Echo CLI with prompt_toolkit
- **Phase 2**: OpenAI Agent (Day 1-2) - Add AI responses
- **Phase 3**: Klavis Integration (Day 2-3) - GitHub tools via Klavis
- **Phase 4**: Enhanced CLI (Day 3-4) - Rich features and formatting
- **Phase 5**: Polish (Day 4-5) - Performance and UX improvements
- **Phase 6**: Testing & Docs (Day 5-6) - Quality and documentation

**Total Timeline**: 6 days for complete implementation with progressive enhancement
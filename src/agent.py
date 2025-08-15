"""OpenAI agent for handling conversations with GitHub tools."""

from typing import List, Iterator, Optional

from openai import OpenAI
from openai.types.chat import ChatCompletionMessageParam

from .config import Config
from .tools import KlavisTools


class Agent:
    """OpenAI agent with conversation history."""

    def __init__(self, config: Config):
        """Initialize the agent with configuration."""
        self.config = config
        self.client = OpenAI(api_key=config.openai_api_key)
        self.messages: List[ChatCompletionMessageParam] = []
        self.tools: Optional[KlavisTools] = None
        self.github_tools = []

        # Initialize GitHub tools if Klavis is configured
        if config.klavis_api_key:
            self.tools = KlavisTools(config)
            self.github_tools = self.tools.discover_tools()

        self._init_system_prompt()

    def _init_system_prompt(self):
        """Initialize the system prompt for GitHub assistant."""
        if self.github_tools:
            system_prompt = f"""You are a helpful GitHub assistant with access to {len(self.github_tools)} GitHub API tools.
You can help users understand and manage their GitHub accounts using real data.

When a user asks about their GitHub account, repositories, issues, or pull requests, 
use the available tools to get current information. Be concise, friendly, and helpful."""
        else:
            system_prompt = """You are a helpful GitHub assistant. You help users understand and manage their GitHub accounts.
            
You can answer general questions about GitHub and provide guidance.
Be concise, friendly, and helpful."""

        self.messages.append({"role": "system", "content": system_prompt})

    def add_user_message(self, content: str):
        """Add a user message to the conversation."""
        self.messages.append({"role": "user", "content": content})

    def add_assistant_message(self, content: str):
        """Add an assistant message to the conversation."""
        self.messages.append({"role": "assistant", "content": content})

    def get_response(self, user_input: str) -> str:
        """Get a non-streaming response from the agent."""
        self.add_user_message(user_input)

        response = self.client.chat.completions.create(
            model=self.config.openai_model,
            messages=self.messages,
            temperature=0.7,
        )

        assistant_message = response.choices[0].message.content or ""
        self.add_assistant_message(assistant_message)

        return assistant_message

    def get_streaming_response(self, user_input: str) -> Iterator[str]:
        """Get a streaming response from the agent with tool execution."""
        self.add_user_message(user_input)

        # Prepare tools for OpenAI if available
        tools_param = None
        if self.github_tools and self.tools:
            tools_param = self.tools.get_tools_for_openai()

        # Use non-streaming for tool calls, streaming for final response
        response = self.client.chat.completions.create(
            model=self.config.openai_model,
            messages=self.messages,
            tools=tools_param,
            temperature=0.7,
        )

        message = response.choices[0].message

        # Check if there are tool calls
        if message.tool_calls:
            # Add the assistant message with tool calls
            self.messages.append(
                {
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": tc.type,
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in message.tool_calls
                    ],
                }
            )

            # Execute each tool call
            for tool_call in message.tool_calls:
                yield f"🔧 Calling {tool_call.function.name}...\n"

                import json

                tool_args = json.loads(tool_call.function.arguments)
                result = self.tools.execute_tool(tool_call.function.name, tool_args)

                # Add tool result to messages
                self.messages.append(
                    {"role": "tool", "content": result, "tool_call_id": tool_call.id}
                )

            # Get final response after tool execution
            final_response = self.client.chat.completions.create(
                model=self.config.openai_model,
                messages=self.messages,
                temperature=0.7,
                stream=True,
            )

            full_response = ""
            for chunk in final_response:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content

            # Add the final response to history
            self.add_assistant_message(full_response)
        else:
            # No tool calls, just return the response
            if message.content:
                for char in message.content:
                    yield char
                self.add_assistant_message(message.content)
            else:
                yield "I don't have a response to that."

    def clear_history(self):
        """Clear conversation history except system prompt."""
        self.messages = self.messages[:1]  # Keep only system prompt

    def get_conversation_length(self) -> int:
        """Get the number of messages in the conversation."""
        return len(self.messages) - 1  # Exclude system prompt

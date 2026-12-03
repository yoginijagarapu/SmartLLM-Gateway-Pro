
import json
import logging

import httpx

from app.config import settings
from app.tools.registry import get_tool, get_available_tools


logger = logging.getLogger(__name__)


class AIAgent:

    def __init__(self):
        self.available_tools = get_available_tools()
        self.base_url = (
            "https://api.groq.com/openai/v1/chat/completions"
        )

        # Explicit allowlist of tools available to Groq.
        self.tool_definitions = [
            {
                "type": "function",
                "function": {
                    "name": "calculate",
                    "description": "Safely calculate a mathematical expression.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "expression": {
                                "type": "string",
                                "description": "Mathematical expression, for example 250 * 48"
                            }
                        },
                        "required": ["expression"],
                        "additionalProperties": False
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "analyze_text",
                    "description": "Analyze text and return word, character, sentence and paragraph counts.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "Text to analyze"
                            }
                        },
                        "required": ["text"],
                        "additionalProperties": False
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_current_datetime",
                    "description": "Get the current date, time and day in India.",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "additionalProperties": False
                    }
                }
            }
        ]

    def execute_tool(self, tool_name: str, arguments: dict):

        if tool_name not in self.available_tools:
            raise ValueError(
                f"Tool '{tool_name}' is not allowed."
            )

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a dictionary.")

        tool = get_tool(tool_name)

        if tool_name == "calculate":
            expression = arguments.get("expression")

            if not isinstance(expression, str):
                raise ValueError("A string expression is required.")

            return tool(expression)

        if tool_name == "analyze_text":
            text = arguments.get("text")

            if not isinstance(text, str):
                raise ValueError("A string of text is required.")

            return tool(text)

        if tool_name == "get_current_datetime":
            if arguments:
                raise ValueError(
                    "Date and time tool does not accept arguments."
                )

            return tool()

        raise ValueError("Unsupported tool.")

    async def run(self, user_message: str):
        """
        Send a user request to Groq, execute approved tool calls,
        and return the final LLM response.
        """

        if not settings.GROQ_API_KEY:
            raise ValueError("Groq API key is not configured.")

        if not isinstance(user_message, str) or not user_message.strip():
            raise ValueError("User message cannot be empty.")

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful AI agent. "
                    "Use the available tools when they are useful. "
                    "Never claim a tool was executed unless its result "
                    "is provided to you."
                )
            },
            {
                "role": "user",
                "content": user_message
            }
        ]

        async with httpx.AsyncClient(timeout=60.0) as client:

            # Limit tool-calling rounds to prevent endless loops.
            for _ in range(4):

                payload = {
                    "model": settings.GROQ_MODEL,
                    "messages": messages,
                    "tools": self.tool_definitions,
                    "tool_choice": "auto",
                    "temperature": 0.2,
                    "max_completion_tokens": 1000
                }

                response = await client.post(
                    self.base_url,
                    headers=headers,
                    json=payload
                )

                response.raise_for_status()

                result = response.json()
                assistant_message = result["choices"][0]["message"]

                messages.append(assistant_message)

                tool_calls = assistant_message.get("tool_calls")

                if not tool_calls:
                    return {
                        "success": True,
                        "response": assistant_message.get("content") or ""
                    }

                for tool_call in tool_calls:

                    function_data = tool_call["function"]
                    tool_name = function_data["name"]

                    try:
                        arguments = json.loads(
                            function_data.get("arguments", "{}")
                        )

                        tool_result = self.execute_tool(
                            tool_name,
                            arguments
                        )

                        content = json.dumps(tool_result)

                    except (ValueError, TypeError, json.JSONDecodeError) as exc:
                        content = json.dumps({
                            "success": False,
                            "error": str(exc)
                        })

                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call["id"],
                        "content": content
                    })

            raise RuntimeError(
                "Agent reached the maximum number of tool-calling rounds."
            )


ai_agent = AIAgent()

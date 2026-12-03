
from app.tools.calculator import calculate
from app.tools.text_analyzer import analyze_text
from app.tools.datetime_tool import get_current_datetime


# Register all tools that the AI agent is allowed to use.
TOOL_REGISTRY = {
    "calculate": calculate,
    "analyze_text": analyze_text,
    "get_current_datetime": get_current_datetime
}


def get_tool(tool_name: str):
    """
    Return a registered tool by its name.
    """

    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        raise ValueError(
            f"Tool '{tool_name}' is not registered."
        )

    return tool


def get_available_tools():
    """
    Return the names of all registered tools.
    """

    return list(TOOL_REGISTRY.keys())

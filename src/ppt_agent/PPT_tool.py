from langchain_core.tools import tool

from .agent import ppt_agent


@tool
def create_presentation(request: str) -> str:
    """Create a PowerPoint presentation based on the user's request."""

    result = ppt_agent.invoke(
        {
            "user_request": request
        }
    )

    return result["output_path"]

from backend.services.web_search_service import search_web
from backend.services.calculator_service import evaluate_expression


# Central registry of tools available to Argus
TOOL_REGISTRY = {

    "search_web": {
        "description": (
            "Search the internet for current information, "
            "recent news, events and updates."
        ),

        "function": search_web,

        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query."
                }
            },
            "required": ["query"],
            "additionalProperties": False
        }
    },

    "calculate": {
        "description": (
            "Perform mathematical calculations involving "
            "addition, subtraction, multiplication, division, "
            "percentages and powers."
        ),

        "function": evaluate_expression,

        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "A mathematical expression."
                }
            },
            "required": ["expression"],
            "additionalProperties": False
        }
    }

}


# Return tool definitions for the LLM
def get_tool_definitions():

    definitions = []

    for tool_name, tool_details in TOOL_REGISTRY.items():

        definitions.append({
            "type": "function",
            "function": {
                "name": tool_name,
                "description": tool_details["description"],
                "parameters": tool_details["parameters"]
            }
        })

    return definitions


# Execute a registered tool safely
def execute_registered_tool(
    tool_name: str,
    arguments: dict
):

    tool = TOOL_REGISTRY.get(tool_name)

    if tool is None:
        raise ValueError(
            f"Tool '{tool_name}' is not registered."
        )

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    print(f"\nARGUS TOOL SELECTED: {tool_name}\n")

    try:
        function = tool["function"]

        return function(**arguments)

    except (ValueError, ZeroDivisionError) as e:
        return {
            "success": False,
            "error": str(e)
        }

    except Exception:
        return {
            "success": False,
            "error": (
                f"The {tool_name} tool could not complete "
                "the requested operation. Please try again."
            )
        }

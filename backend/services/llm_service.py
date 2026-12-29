
import json

from groq import Groq

from backend.config.settings import GROQ_API_KEY
from backend.services.web_search_service import search_web


# Initialize Groq client
client = Groq(
    api_key=GROQ_API_KEY,
    timeout=30.0,
    max_retries=2
)

MODEL_NAME = "openai/gpt-oss-120b"

MAX_HISTORY_MESSAGES = 10
MAX_TOOL_CALLS = 3


# Define tools available to Argus
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": (
                "Search the internet for current information, "
                "recent news, events, updates, and information "
                "that requires online research."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query."
                    }
                },
                "required": ["query"]
            }
        }
    }
]


# Prepare messages for the AI model
def prepare_messages(
    message: str,
    history: list = None,
    summary: str = ""
):

    if not message or not message.strip():
        raise ValueError("Message cannot be empty.")

    system_prompt = (
        "You are Argus, a helpful, intelligent and "
        "professional AI assistant. "
        "Use conversation history and summaries to "
        "provide relevant contextual answers. "
        "When current or recent information is needed, "
        "use the available web search tool. "
        "When using web search results, provide relevant "
        "source URLs in your answer. "
        "Never invent search results or sources."
    )

    if summary:
        system_prompt += (
            "\n\nOlder Conversation Summary:\n"
            + summary
            + "\n\nUse this summary as background context. "
            "Recent conversation messages take priority."
        )

    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]

    if history:
        messages.extend(history[-MAX_HISTORY_MESSAGES:])

    messages.append({
        "role": "user",
        "content": message
    })

    return messages


# Execute a requested tool
def execute_tool(tool_name: str, arguments: dict):

    if tool_name == "search_web":

        query = arguments.get("query")

        if not query or not query.strip():
            raise ValueError("Search query cannot be empty.")

        return search_web(
            query=query,
            max_results=5
        )

    raise ValueError("Unknown tool requested by Argus.")


# Generate AI response with tool calling
def generate_response(
    message: str,
    history: list = None,
    summary: str = ""
) -> str:

    messages = prepare_messages(
        message,
        history,
        summary
    )

    try:
        for _ in range(MAX_TOOL_CALLS + 1):

            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.7,
                max_tokens=1024
            )

            if not response.choices:
                raise RuntimeError(
                    "The AI model returned an empty response."
                )

            assistant_message = response.choices[0].message

            # No tool requested: return the final answer
            if not assistant_message.tool_calls:

                answer = assistant_message.content

                if not answer or not answer.strip():
                    raise RuntimeError(
                        "The AI model returned no readable content."
                    )

                return answer.strip()

            # Add the model's tool-call request
            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            # Execute requested tools
            for tool_call in assistant_message.tool_calls:

                tool_name = tool_call.function.name

                arguments = json.loads(
                    tool_call.function.arguments
                )

                tool_result = execute_tool(
                    tool_name,
                    arguments
                )

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(tool_result)
                })

        raise RuntimeError("Maximum tool-call limit reached.")

    except ValueError:
        raise

    except Exception as e:
        raise RuntimeError(
            "Argus could not generate a response. "
            "Please try again later."
        ) from e


# Generate streaming AI response with tool calling
def generate_response_stream(
    message: str,
    history: list = None,
    summary: str = ""
):

    messages = prepare_messages(
        message,
        history,
        summary
    )

    try:
        for _ in range(MAX_TOOL_CALLS + 1):

            stream = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                temperature=0.7,
                max_tokens=1024,
                stream=True
            )

            tool_calls = {}
            has_tool_calls = False

            for chunk in stream:

                if not chunk.choices:
                    continue

                delta = chunk.choices[0].delta

                # Stream normal response content
                if delta.content:
                    yield delta.content

                # Collect tool calls
                if delta.tool_calls:

                    has_tool_calls = True

                    for tool_delta in delta.tool_calls:

                        index = tool_delta.index

                        if index not in tool_calls:
                            tool_calls[index] = {
                                "id": "",
                                "type": "function",
                                "function": {
                                    "name": "",
                                    "arguments": ""
                                }
                            }

                        current_tool = tool_calls[index]

                        if tool_delta.id:
                            current_tool["id"] = tool_delta.id

                        if tool_delta.type:
                            current_tool["type"] = tool_delta.type

                        if tool_delta.function:

                            if tool_delta.function.name:
                                current_tool["function"]["name"] = (
                                    tool_delta.function.name
                                )

                            if tool_delta.function.arguments:
                                current_tool["function"]["arguments"] += (
                                    tool_delta.function.arguments
                                )

            # No tool requested: response is complete
            if not has_tool_calls:
                return

            # Sort tool calls by original index
            completed_tool_calls = [
                tool_calls[index]
                for index in sorted(tool_calls)
            ]

            # Add assistant tool-call message
            messages.append({
                "role": "assistant",
                "content": None,
                "tool_calls": completed_tool_calls
            })

            # Execute requested tools
            for tool_call in completed_tool_calls:

                tool_name = tool_call["function"]["name"]

                arguments = json.loads(
                    tool_call["function"]["arguments"]
                )

                tool_result = execute_tool(
                    tool_name,
                    arguments
                )

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call["id"],
                    "content": json.dumps(tool_result)
                })

        raise RuntimeError("Maximum tool-call limit reached.")

    except ValueError:
        raise

    except Exception as e:
        raise RuntimeError(
            "Argus could not generate a streaming response. "
            "Please try again later."
        ) from e

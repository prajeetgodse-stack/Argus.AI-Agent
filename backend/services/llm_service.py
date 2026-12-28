
from groq import Groq

from backend.config.settings import GROQ_API_KEY


# Initialize Groq client
client = Groq(
    api_key=GROQ_API_KEY,
    timeout=30.0,
    max_retries=2
)

MODEL_NAME = "openai/gpt-oss-120b"


# Prepare messages for the AI model
def prepare_messages(message: str, history: list = None):

    if not message or not message.strip():
        raise ValueError("Message cannot be empty.")

    messages = [
        {
            "role": "system",
            "content": (
                "You are Argus, a helpful, intelligent "
                "and professional AI assistant. "
                "Use the conversation history to provide "
                "relevant and contextual answers."
            )
        }
    ]

    if history:
        messages.extend(history)

    messages.append({
        "role": "user",
        "content": message
    })

    return messages


# Generate normal AI response
def generate_response(message: str, history: list = None) -> str:

    messages = prepare_messages(message, history)

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.7,
            max_tokens=1024
        )

        if not response.choices:
            raise RuntimeError("The AI model returned an empty response.")

        answer = response.choices[0].message.content

        if not answer or not answer.strip():
            raise RuntimeError("The AI model returned no readable content.")

        return answer.strip()

    except ValueError:
        raise

    except Exception as e:
        raise RuntimeError(
            "Argus could not generate a response. "
            "Please try again later."
        ) from e


# Generate streaming AI response
def generate_response_stream(message: str, history: list = None):

    messages = prepare_messages(message, history)

    try:
        stream = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
            stream=True
        )

        for chunk in stream:

            if not chunk.choices:
                continue

            content = chunk.choices[0].delta.content

            if content:
                yield content

    except ValueError:
        raise

    except Exception as e:
        raise RuntimeError(
            "Argus could not generate a streaming response. "
            "Please try again later."
        ) from e

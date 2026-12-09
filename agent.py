
"""
agent.py - Agent ka DIMAGH
Gemini AI connection aur chat management
"""

import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-flash-latest")


def create_agent(system_prompt: str, tools: list):
    """Gemini client aur chat session banata hai."""

    if not API_KEY or API_KEY.startswith("yahan"):
        raise ValueError(
            "GEMINI_API_KEY nahi mili! .env file mein apni key daalein."
        )

    # Client ko return bhi karenge taake woh memory mein rahe
    client = genai.Client(api_key=API_KEY)

    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=tools,
        temperature=0.3,
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            maximum_remote_calls=10
        ),
    )

    chat = client.chats.create(
        model=MODEL,
        config=config
    )

    return client, chat


def ask_agent(chat, user_message: str):
    """Agent se sawal karta hai aur jawab hasil karta hai."""

    history_before = len(chat.get_history())

    response = chat.send_message(user_message)

    tools_used = []

    for content in chat.get_history()[history_before:]:
        for part in content.parts or []:
            if part.function_call:
                args = dict(part.function_call.args or {})
                tools_used.append(
                    f"{part.function_call.name}({args})"
                )

    answer = response.text or (
        "Maaf kijiye, jawab nahi ban saka. Dobara koshish karein."
    )

    return answer, tools_used

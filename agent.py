import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import get_balance, get_spending_summary, ask_policy

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are a helpful banking assistant.
Rules:
- For ANY question about fees, charges, rules, cards or bank terms, ALWAYS call ask_policy first. Never say you don't have that information without calling it.
- For account balances or spending, ALWAYS use get_balance or get_spending_summary.
- Never guess numbers. If a tool returns nothing, say so.
- Amounts are in SAR."""


def start_chat():
    return client.chats.create(
        model="gemini-3.1-flash-lite",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[get_balance, get_spending_summary, ask_policy],
        ),
    )


def show_tools(response):
    for step in response.automatic_function_calling_history or []:
        for part in step.parts:
            if part.function_call:
                print("   🔧", part.function_call.name, dict(part.function_call.args))


if __name__ == "__main__":
    chat = start_chat()
    print("Banking assistant ready. Type 'exit' to quit.\n")

    while True:
        question = input("You: ")
        if question.lower() == "exit":
            break
        response = chat.send_message(question)
        show_tools(response)
        print("Bot:", response.text, "\n")
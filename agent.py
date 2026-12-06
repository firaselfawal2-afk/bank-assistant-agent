import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import get_balance, get_spending_summary, ask_policy

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

SYSTEM_PROMPT = """You are a helpful banking assistant.
Use the tools to look up account data and bank policies.
Never guess numbers. If a tool returns nothing, say so.
Amounts are in SAR."""


def run_agent(question):
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[get_balance, get_spending_summary, ask_policy],
        ),
    )

    for step in response.automatic_function_calling_history or []:
        for part in step.parts:
            if part.function_call:
                print("🔧 tool:", part.function_call.name, dict(part.function_call.args))

    return response.text


if __name__ == "__main__":
    print(run_agent("What's Lina's total balance across her accounts?"))
    print("=" * 40)
    print(run_agent("What did Ahmed spend the most on in the last 3 months, and what happens if he pays his card late?"))
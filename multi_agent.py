import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from tools import get_balance, get_spending_summary, ask_policy

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = "gemini-3.1-flash-lite"

ROUTER_PROMPT = """You route banking customer messages. Reply with ONE word only:
ACCOUNTS - balances, spending, transactions
POLICY - fees, charges, rules, cards, bank terms
OTHER - anything else"""

ACCOUNTS_PROMPT = """You are the accounts specialist of a bank.
Always use your tools for balances and spending. Never guess numbers. Amounts are in SAR."""

POLICY_PROMPT = """You are the policy specialist of a bank.
ALWAYS call ask_policy for every question. Never answer from your own knowledge."""


def make_agent(prompt, tools):
    return client.chats.create(
        model=MODEL,
        config=types.GenerateContentConfig(system_instruction=prompt, tools=tools),
    )


def route(question):
    response = client.models.generate_content(
        model=MODEL,
        contents=question,
        config=types.GenerateContentConfig(system_instruction=ROUTER_PROMPT),
    )
    return response.text.strip().upper()


if __name__ == "__main__":
    specialists = {
        "ACCOUNTS": make_agent(ACCOUNTS_PROMPT, [get_balance, get_spending_summary]),
        "POLICY": make_agent(POLICY_PROMPT, [ask_policy]),
    }
    print("Multi-agent banking assistant ready. Type 'exit' to quit.\n")

    while True:
        question = input("You: ")
        if question.lower() == "exit":
            break

        team = route(question)
        print(f"   🧭 router -> {team}")

        if team in specialists:
            answer = specialists[team].send_message(question).text
        else:
            answer = "Sorry, I can only help with your accounts and bank policies."

        print("Bot:", answer, "\n")
# Banking Assistant: Multi-Agent AI with Tools, SQL and MCP

An AI banking assistant that answers customer questions by **choosing and calling tools**: it reads real account data from a PostgreSQL database and asks a separate policy service (my [Bank Policy Q&A RAG API](https://github.com/firaselfawal2-afk/bank-policy-qa)) about fees and rules.

Instead of a customer waiting on the phone or searching through the app and long documents, they just ask in plain words and the assistant gets the answer from the right place, whether its their balance, their spending or the bank rules.

## Demo

**You:** What's Lina's balance?
**Router:** ACCOUNTS -> `get_balance(Lina)`
**Bot:** Checking 15,300 SAR, savings 9,000 SAR.

**You:** How much did she spend on restaurants in the last 3 months?
**Router:** ACCOUNTS -> `get_spending_summary(Lina, 3)`
**Bot:** 1,562.31 SAR. *(It remembers that "she" means Lina.)*

**You:** What happens if I pay my card late?
**Router:** POLICY -> `ask_policy(...)`
**Bot:** A late payment fee may apply after a 23-day grace period...

**You:** What's the weather in Riyadh?
**Router:** OTHER -> polite refusal (stays on topic)

![Multi-agent demo](images/multi_agent.png)

## Architecture

```
User question
     |
  Router agent  (decides: ACCOUNTS / POLICY / OTHER)
     |                       |
Accounts agent          Policy agent
     |                       |
get_balance             ask_policy  --->  Policy RAG API (Project 1, FastAPI + Chroma + Gemini)
get_spending_summary
     |
PostgreSQL (Docker)
```

The same tools are also exposed through an **MCP server**, so any MCP-compatible AI app can use them.

## Features

- **Tool-calling agent** (Google Gemini) that picks the right tool from each function's name, type hints and docstring
- **Multi-agent routing:** a router agent sends each question to a specialist with only the tools it needs
- **Chat memory:** follow-up questions like "how much did *she* spend?" work
- **Guardrails:** strict tool-use rules, "never guess numbers", and off-topic refusal
- **Tracing:** every tool call is logged, to see what the agent actually did
- **MCP server** exposing the tools, tested with a standalone MCP client
- **Microservices:** the agent calls the policy RAG API over HTTP, with timeouts and graceful failure

## Database and SQL

PostgreSQL 17 running in Docker Compose, with customers, accounts and transactions (seed data generated with `generate_series`).

| File | What it shows |
|---|---|
| `queries/01_join.sql` | JOINs across 3 tables, total spending per customer |
| `queries/02_window.sql` | CTE + window functions: monthly rank and running total per customer |
| `queries/03_recursive.sql` | Recursive CTE that follows a customer referral chain to any depth |
| `procedures.sql` | `transfer_money` stored procedure: all-or-nothing transfer with row locking and an insufficient-funds check |

![Insufficient funds](images/insufficient_funds.png)

## Tech stack

Python · Google Gemini · MCP · PostgreSQL · psycopg · SQL (window functions, recursive CTEs, stored procedures) · FastAPI (policy service) · Docker Compose · Pytest · Git

## Run it

1. Build the policy service image from [bank-policy-qa](https://github.com/firaselfawal2-afk/bank-policy-qa): `docker build -t bank-policy-qa .`
2. Create a `.env` file in this project:
```
POSTGRES_PASSWORD=your-password
DATABASE_URL=postgresql://bank:your-password@localhost:5432/bank
GEMINI_API_KEY=your-key
```
3. Start the database and policy API:
```
docker compose up -d
```
4. Create the tables and data (PowerShell):
```
Get-Content schema.sql | docker compose exec -T db psql -U bank -d bank
Get-Content seed.sql | docker compose exec -T db psql -U bank -d bank
Get-Content procedures.sql | docker compose exec -T db psql -U bank -d bank
```
5. Install and run:
```
pip install -r requirements.txt
python multi_agent.py
```

**Tests:** `pytest` (includes a SQL injection test and a "policy service down" test)
**MCP test:** `python test_mcp.py`

## What I learned

- **Agents are non-deterministic:** my agent once skipped the policy tool and claimed it had no information. I added tracing to see which tools actually ran, confirmed the tool wasn't called, and fixed it with explicit tool-use rules in the system prompt.
- **Specialists beat one big agent:** giving each agent only the tools it needs makes its choices more reliable.
- **Safe SQL:** parameterized queries block SQL injection, and a test proves it.
- **Libraries move fast:** the MCP SDK renamed its main class in version 2; reading the error message carefully gave the fix.

## Known limitations

- A question with two parts (e.g. a balance and a fee) is routed to only one specialist.
- Each specialist keeps its own memory.
- Agent quality is checked by hand; next step is an evaluation set of real questions.

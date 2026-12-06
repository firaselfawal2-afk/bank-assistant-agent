from mcp.server.mcpserver import MCPServer
from tools import get_balance, get_spending_summary, ask_policy

mcp = MCPServer("bank-assistant")

mcp.add_tool(get_balance)
mcp.add_tool(get_spending_summary)
mcp.add_tool(ask_policy)

if __name__ == "__main__":
    mcp.run(transport="stdio")
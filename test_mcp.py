import asyncio
from mcp import Client
from mcp_server import mcp


async def main():
    async with Client(mcp) as client:
        tools = await client.list_tools()
        for tool in tools.tools:
            print("Tool:", tool.name)

        print("---")
        result = await client.call_tool("get_balance", {"customer_name": "Lina"})
        for item in result.content:
            print(item.text)


asyncio.run(main())
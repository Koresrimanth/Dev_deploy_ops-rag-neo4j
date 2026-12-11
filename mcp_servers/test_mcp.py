
# import asyncio
# from pathlib import Path

# from langchain.mcp import MCPAdapter


# # Absolute path to the MCP server
# BASE_DIR = Path(__file__).resolve().parent

# SERVER_PATH = (
#     BASE_DIR / "database_server.py"
# )


# async def main():

#     print("Connecting to MCP server...")

#     async with MCPAdapter(SERVER_PATH) as adapter:

#         print("MCP connection established!")

#         # Dynamically discover available tools
#         tools = await adapter.list_tools()

#         print("\nDiscovered MCP Tools:")

#         for tool in tools:

#             print(f"\nTool name: {tool.name}")
#             print(f"Description: {tool.description}")

#             print(
#                 f"Input schema: "
#                 f"{tool.args_schema}"
#             )

#         print(f"\nTotal tools discovered: {len(tools)}")


# if __name__ == "__main__":

#     asyncio.run(main())





import asyncio

from mcp_agent.graph import run_mcp_agent


async def main():

    queries = [
        "What is the price of MCU001?",
        "How many units of MCU001 are available?",
        "Give me the price and available quantity of MCU001.",
        "Find all products in the Microcontrollers category."
    ]

    for query in queries:

        print("\n" + "=" * 60)
        print("USER:", query)

        response = await run_mcp_agent(query)

        print("\nMCP AGENT RESPONSE:")
        print(response)

        print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

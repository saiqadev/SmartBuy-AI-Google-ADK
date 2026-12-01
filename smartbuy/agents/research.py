"""Local ADK product-research specialist using MCP catalogue tools."""

import os
import sys

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset, StdioConnectionParams
from dotenv import load_dotenv
from mcp import StdioServerParameters

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# ADK launches the MCP server over stdio when product research is needed.
product_tools = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-m", "smartbuy.tools.mcp_server"],
        )
    )
)

product_research_agent = Agent(
    name="product_research_agent",
    model=MODEL,
    description="Searches SmartBuy's fictional Pakistan product catalogue.",
    instruction=(
        "Use MCP product tools for every catalogue lookup. The catalogue contains "
        "fictional demo products only, not live Pakistani store listings. Say this "
        "clearly. Never invent prices, stock, ratings, warranties or URLs."
    ),
    tools=[product_tools],
)

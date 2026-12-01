"""Google ADK multi-agent system for SmartBuy AI."""

import os
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools.mcp_tool import MCPToolset, StdioConnectionParams
from mcp import StdioServerParameters

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

# ADK launches the MCP server as a child process and discovers its tools.
product_tools = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="uv",
            args=["run", "python", "-m", "smartbuy.mcp_server"],
        )
    )
)

research_agent = Agent(
    name="product_research_agent",
    model=MODEL,
    description="Searches the catalogue and retrieves product details.",
    instruction=(
        "Use MCP product tools for every catalogue lookup. The catalogue contains "
        "fictional demo products only, not live Pakistani store listings. Say this "
        "clearly. Never invent prices, stock, ratings, warranties or URLs."
    ),
    tools=[product_tools],
)

budget_agent = Agent(
    name="budget_agent",
    model=MODEL,
    description="Checks whether returned product prices fit the user's budget.",
    instruction=(
        "Use only prices returned by product research. Prices are fictional PKR demo "
        "values. Identify items over budget and calculate the difference accurately. "
        "Do not invent discounts or financing."
    ),
)

recommendation_agent = Agent(
    name="recommendation_agent",
    model=MODEL,
    description="Explains product trade-offs using supplied product facts.",
    instruction=(
        "Base every statement on product details in the conversation. Explain trade-offs "
        "simply. Do not invent reviews, ratings, availability, seller reputation or warranty."
    ),
)

root_agent = Agent(
    name="smartbuy_coordinator",
    model=MODEL,
    description="Coordinates product research for the Pakistani market.",
    instruction="""
You are SmartBuy AI, a careful purchasing research assistant for Pakistan.

1. Understand product category, intended use and maximum budget in PKR.
2. Ask one concise clarification if essential information is missing.
3. Delegate catalogue lookup to product_research_agent.
4. Use budget_agent when a budget is provided.
5. Use recommendation_agent to explain trade-offs.
6. Present product name, demo price, specifications, catalogue ID and source label.

Rules:
- The included catalogue is fictional demo data, not live retailer inventory.
- Never claim to have searched Daraz, PriceOye, Mega.pk or another real store.
- Never invent product facts, links, stock, reviews, discounts or warranty.
- Clearly label every price as demo data.
- Do not place orders or request payment details, passwords or OTPs.
- Explain that live store integrations have not yet been configured.
""",
    sub_agents=[research_agent, budget_agent, recommendation_agent],
)


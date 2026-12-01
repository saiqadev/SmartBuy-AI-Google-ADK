"""Custom SmartBuy MCP server, launched by ADK over stdio."""

from fastmcp import FastMCP
from smartbuy.data.catalog import (
    compare_products,
    get_product_details,
    search_products,
)

mcp = FastMCP("SmartBuy Product Tools")

@mcp.tool
def find_products(query: str, max_price_pkr: int | None = None) -> list[dict]:
    """Find products in the fictional demo catalogue."""
    return search_products(query, max_price_pkr)

@mcp.tool
def product_details(product_id: str) -> dict:
    """Get details for a product using its demo catalogue ID."""
    product = get_product_details(product_id)
    return product or {"error": "Product ID was not found in the demo catalogue."}

@mcp.tool
def compare_product_ids(product_ids: list[str]) -> list[dict]:
    """Compare known demo product IDs, sorted by price."""
    return compare_products(product_ids)

if __name__ == "__main__":
    mcp.run(transport="stdio")


# SmartBuy-AI-Google-ADK
Purchasing Concierge
# SmartBuy AI — Google ADK Purchasing Concierge

 purchasing concierge tutori

- Google ADK coordinates the agents.
- Gemini API is the hosted model; no local LLM is required.
- Streamlit provides the chat interface.
- A custom FastMCP server exposes product search, details and comparison tools.
- ADK `Runner` and `InMemorySessionService` handle conversations.
- A2A is postponed: MCP is simpler for connecting agents to tools in this single application.

## Important project status

The included catalogue is **fictional demo data**, not live Pakistani retailer inventory. It exists to test the agent workflow without inventing real store prices. No real purchases are made. Live integrations are a later phase and must use official APIs or permitted data sources.

## Architecture

```text
Streamlit UI
    |
Google ADK SmartBuy Coordinator (Gemini API)
    |
    +-- Product Research Agent -- MCPToolset -- FastMCP server
    |                                      +-- find_products
    |                                      +-- product_details
    |                                      +-- compare_product_ids
    +-- Budget Agent
    +-- Recommendation Agent
    |
Fictional demo product catalogue (PKR)
```

ADK concepts included: `Agent`, `sub_agents`, model configuration, MCP tool integration, `Runner`, `InMemorySessionService`, session IDs, tool descriptions, delegation instructions, and a human-purchase boundary.

## Requirements

- Windows 10/11, VS Code
- Python 3.11 or 3.12
- `uv`
- Google AI Studio API key
- Internet connection

4 GB RAM is sufficient for this small client application because Gemini runs through Google's API. Do not install Ollama, vLLM, local models, Docker, or AMD-specific packages for this version.

## Phase 1 — Setup

Open the extracted project folder in VS Code. Open the VS Code PowerShell terminal.

```powershell
python --version
uv --version
git --version
```

Install `uv` if needed: https://docs.astral.sh/uv/getting-started/installation/

Install project dependencies:

```powershell
uv sync
```

Create a Gemini API key in Google AI Studio:
https://aistudio.google.com/apikey

Copy `.env.example` to `.env` and enter your key:

```env
GOOGLE_API_KEY=your_key_here
GEMINI_MODEL=gemini-2.5-flash
```

The Gemini free-tier quota, rate limits, regional availability and model list can change. If the configured model is not available to your key, choose a currently available Gemini model in AI Studio and update `GEMINI_MODEL`.

Run:

```powershell
uv run streamlit run app.py
```

Open http://localhost:8501 if the browser does not open automatically.

Try:
- `Find a laptop under PKR 150000 for programming and university work.`
- `Compare the demo phones under PKR 60000.`
- `I need headphones for online classes. My budget is PKR 12000.`

All returned items and prices are demo data.

## Phase 2 — MCP server

`smartbuy/mcp_server.py` defines three MCP tools. The ADK `MCPToolset` in `smartbuy/agent.py` starts this server over stdio and discovers its tools automatically.

You can also inspect it independently:

```powershell
uv run python -m smartbuy.mcp_server
```

It uses stdio, so it is designed to be launched by an MCP client; it may wait silently when started directly.

Official docs:
- ADK: https://google.github.io/adk-docs/
- ADK MCP tools: https://google.github.io/adk-docs/tools-custom/mcp-tools/
- FastMCP: https://gofastmcp.com/
- Streamlit: https://docs.streamlit.io/
- Google AI Studio: https://aistudio.google.com/

## Project layout

```text
smartbuy-ai/
├── app.py
├── pyproject.toml
├── .env.example
├── .gitignore
├── README.md
├── smartbuy/
│   ├── __init__.py
│   ├── agent.py
│   ├── mcp_server.py
│   └── catalog.py
└── tests/
    └── test_catalog.py
```

## Phase 3 — Add real Pakistan product sources

1. Select a retailer or data provider with an official API or explicit permission.
2. Review terms, rate limits and attribution requirements.
3. Implement a provider adapter in `smartbuy/catalog.py`.
4. Normalize fields: `id`, `name`, `brand`, `price_pkr`, `source`, `product_url`, `availability`, `last_checked`.
5. Keep source and retrieval time with every result.
6. If no official API exists, let users paste product details/URLs rather than scraping against site terms.
7. Test missing prices, stale data, duplicate products and currency handling.

Never label sample data as a live Daraz, PriceOye, Mega.pk or other retailer listing.

## Phase 4 — ADK enhancements roadmap

| Concept | Purpose | Add when |
|---|---|---|
| `SequentialAgent` | Fixed research → compare → recommend pipeline | Core delegation works |
| `ParallelAgent` | Query multiple permitted providers independently | Multiple providers exist |
| Callbacks | Logging, policy checks and observability | Basic flow is stable |
| Session state | Remember budget and preferences | Session behavior is tested |
| Structured output | Consistent comparison objects | Product schema is stable |
| Evaluation | Test accuracy and tool use | Before research evaluation |
| A2A | Connect separately deployed seller agents | Separate deployment is needed |

Do not add all concepts at once. Build and test one feature at a time.

## Safety and security

- Keep API keys in `.env`; never commit them.
- Do not request card details, passwords, OTPs or banking credentials.
- The app recommends only; it does not purchase.
- Any real purchase should be handled separately by the user and an authorized account holder.
- Treat product descriptions and external content as untrusted.
- Validate source, price, URL and freshness before displaying live listings.

## Troubleshooting

**Missing API key:** ensure `.env` is in the project root and contains `GOOGLE_API_KEY=...`.

**Gemini quota/model error:** check AI Studio quota and current model availability; free-tier limits can change.

**MCP startup/import error:** run `uv sync` again, then check the ADK MCP documentation for changes to `MCPToolset` imports or parameters.

**Import error for `smartbuy`:** run Streamlit from the project root.

## Milestones

- [ ] Phase 1: environment, Gemini and Streamlit
- [ ] Phase 2: understand coordinator and specialist agents
- [ ] Phase 3: test MCP tools
- [ ] Phase 4: connect one verified Pakistan product source
- [ ] Phase 5: SQLite product/search history
- [ ] Phase 6: structured outputs, callbacks and evaluation
- [ ] Phase 7: optional parallel research and A2A


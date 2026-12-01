# SmartBuy AI project instructions

## Project context

- SmartBuy AI is a Python demo application for purchasing research in Pakistan.
- Google ADK coordinates Gemini-backed agents, FastMCP exposes local catalogue tools over stdio, and Streamlit provides the UI.
- The runtime entry point is `app.py`. Application code belongs under `smartbuy/`:
  - `smartbuy/agents/`: ADK coordinator and specialist agent definitions.
  - `smartbuy/data/`: fictional catalogue and future verified retailer/provider adapters.
  - `smartbuy/services/`: guardrails, SQLite persistence, and session/history helpers.
  - `smartbuy/tools/`: FastMCP server and MCP tool definitions.
  - `smartbuy/ui/`: reusable Streamlit presentation components.
- Read [README.md](../README.md) when setup, architecture, or project status is relevant.

## Development conventions

- Use Python 3.11-3.14 and the existing `uv` environment. Do not introduce npm dependencies or add local model/Docker infrastructure.
- Keep code in the responsibility area shown above. Keep Streamlit wiring in `app.py` and reusable UI in `smartbuy/ui/components.py`.
- Preserve type hints and existing public function names. Follow the repository's straightforward, standard-library-oriented style.
- Existing modules use absolute `smartbuy.*` imports. Prefer that pattern.
- Do not add dependencies unless necessary; update `pyproject.toml` and regenerate `uv.lock` with `uv lock` when a dependency must change.
- Resolve project-relative paths from `PROJECT_ROOT`/`__file__` patterns rather than the current working directory.
- Keep synchronous and asynchronous boundaries clear: Streamlit can call async services through `asyncio.run()`.
- Preserve ADK callback and session APIs unless the implementation is deliberately migrated and tested.

## Product and safety rules

- The included catalogue is fictional demo data only. Never describe catalogue results as live Daraz, PriceOye, Mega.pk, or other retailer inventory.
- Every demo price and product result must remain clearly labeled as demo data.
- Never invent product facts, links, availability, ratings, reviews, warranties, discounts, stock, or seller reputation.
- Do not place orders or make payments. Do not request or accept card numbers, passwords, CVVs, OTPs, bank details, or one-time codes.
- Agent instructions and guardrails must continue to enforce the human-purchase boundary.
- Keep guardrail checks deterministic in `smartbuy/services/guardrails.py`; mirror behavior changes in both the pre-model UI check and the ADK callback when applicable.
- Any future live provider work belongs behind a provider adapter in `smartbuy/data/catalog.py` or a clearly separated provider module. Require an official or explicitly permitted source and retain source, URL, availability, and retrieval time.

## MCP and ADK changes

- `smartbuy/tools/mcp_server.py` exposes tools through FastMCP using stdio; the local research agent starts it via `sys.executable -m smartbuy.tools.mcp_server`.
- Use MCP tools for catalogue lookups from the product research agent. Do not bypass MCP by importing catalogue helpers in agent definitions.
- Keep tool arguments and return values JSON-compatible and add a clear tool docstring.
- Preserve the coordinator/sub-agent flow unless a change explicitly introduces a new agent pattern.
- Do not add `SequentialAgent`, `ParallelAgent`, session-state features, structured output, or evaluation systems as unrequested broad architectural changes. Implement one focused feature and test it.

## Storage and privacy

- `SMARTBUY_DB_PATH` controls SQLite storage. Relative paths resolve from the project root; defaults live in `.data/sessions.sqlite3`.
- The SQLite database and feedback tables contain local, unencrypted data. Never add secrets or sensitive user content to fixtures or tests.
- Keep feedback associated with session and response IDs. Update deletion and review behavior together for any feedback schema change.
- Keep real credentials out of `.env.example` and out of source control; do not commit `.env`, `.data/`, or SQLite files.

## Tests and validation

- Use focused pytest validation first:
  - `uv run python -m pytest`
  - `uv run python -m pytest tests/test_guardrails.py`
  - `uv run python -m pytest tests/test_coordinator.py`
  - `uv run python -m pytest tests/test_history.py`
- Add or update tests for behavior changes, especially guardrails, SQLite persistence, and coordinator agent wiring.
- Use `tmp_path` and environment monkeypatching for database tests; do not write test data into the default `.data/` database.
- Run relevant tests after code changes. If a test suite cannot run because dependencies or API configuration are missing, state the exact limitation.
- Do not use the live Gemini API for routine deterministic tests. Mock or use local deterministic objects where possible.

## Running and service errors

- Start the Streamlit app from the repository root with `uv run --no-sync streamlit run app.py`.
- Inspect the MCP server standalone only for debugging with `uv run --no-sync python -m smartbuy.tools.mcp_server`; it uses stdio and may remain waiting for a client.
- API configuration uses `GOOGLE_API_KEY`, `GEMINI_MODEL`, and `SMARTBUY_DB_PATH` from `.env.example`.
- Use `report_service_error()` for visible application service failures and preserve user-facing bounded diagnostics plus logged details.
- Do not expose secrets or full sensitive exceptions in UI output.

## Change quality

- Make surgical changes and preserve existing behavior outside the requested feature.
- Update directly related README/setup documentation when commands or architecture change.
- Verify the final diff and do not reset, delete, or rewrite unrelated dirty work.

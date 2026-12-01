from smartbuy.agents.coordinator import root_agent
from smartbuy.agents.research import product_research_agent


def test_coordinator_uses_local_research_agent_by_default() -> None:
    assert any(agent is product_research_agent for agent in root_agent.sub_agents)

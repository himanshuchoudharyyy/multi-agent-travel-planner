
import pytest

from app.agents.base_agent import Agent


async def mock_tool():
    return "Tool executed"


class MockModelService:

    async def generate(self, prompt):
        return "Agent reasoning completed"


def create_agent(max_steps=2):
    return Agent(
        name="Test Agent",
        instructions="Test instructions",
        model_service=MockModelService(),
        tools={"test_tool": mock_tool},
        max_steps=max_steps
    )


@pytest.mark.anyio
async def test_tool_execution_increments_steps():
    agent = create_agent()

    result = await agent.execute_tool("test_tool")

    assert result == "Tool executed"
    assert agent.steps == 1


@pytest.mark.anyio
async def test_think_increments_steps():
    agent = create_agent()

    result = await agent.think("Find a suitable flight")

    assert result == "Agent reasoning completed"
    assert agent.steps == 1


@pytest.mark.anyio
async def test_agent_blocks_operations_after_max_steps():
    agent = create_agent(max_steps=1)

    await agent.execute_tool("test_tool")

    with pytest.raises(RuntimeError, match="maximum step limit"):
        await agent.execute_tool("test_tool")

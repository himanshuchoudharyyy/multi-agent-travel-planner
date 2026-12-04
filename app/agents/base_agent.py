
from collections.abc import Awaitable, Callable
from typing import Any


class Agent:

    def __init__(
        self,
        name: str,
        instructions: str,
        model_service,
        tools: dict | None = None,
        max_steps: int = 5
    ):
        self.name = name
        self.instructions = instructions
        self.model_service = model_service
        self.tools = tools or {}

        self.MAX_STEPS = max_steps
        self.steps = 0

    def _consume_step(self):

        if self.steps >= self.MAX_STEPS:
            raise RuntimeError(
                f"{self.name} reached its maximum step limit"
            )

        self.steps += 1

    async def think(self, task: str) -> str:

        self._consume_step()

        prompt = f"""
Agent: {self.name}

Instructions:
{self.instructions}

Available tools:
{list(self.tools.keys())}

Task:
{task}
"""

        return await self.model_service.generate(prompt)

    async def execute_tool(self, tool_name: str, **kwargs):

        if tool_name not in self.tools:
            raise ValueError(
                f"{self.name} does not have access to {tool_name}"
            )

        self._consume_step()

        return await self.tools[tool_name](**kwargs)


def agentAsTool(
    agent_factory: Callable[[], Agent],
    handler: Callable[..., Awaitable[Any]]
):

    async def run_agent(*args, **kwargs):

        agent = agent_factory()
        agent.steps = 0

        return await handler(agent, *args, **kwargs)

    run_agent.tool_name = handler.__name__

    return run_agent

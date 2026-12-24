from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from typing_extensions import Annotated, Doc

from .components import Cursor, Limit, Manager, Search
from .schema import AiAgent, AiAgentVersion, AiModel, PublicAiAgent, PublicAiTool
from .utils import compact_dict


@dataclass
class Ai(Manager):
    """Manage AI models, tools and agents"""

    path: ClassVar[str] = "ai"

    async def models(
        self, *, search: Search = None, limit: Limit = None, cursor: Cursor = None
    ) -> list[AiModel]:
        """List models"""
        data = await self.cli.get(
            f"{self.url}/models",
            params=compact_dict(search=search, limit=limit, cursor=cursor),
        )
        return [AiModel(**m) for m in data]

    async def get_model(self, model_id: str) -> AiModel:
        """Get a model"""
        data = await self.cli.get(f"{self.url}/models/{model_id}")
        return AiModel(**data)

    async def tools(self) -> list[PublicAiTool]:
        """List tools"""
        data = await self.cli.get(f"{self.url}/tools")
        return [PublicAiTool(**t) for t in data]

    async def agents(
        self, *, search: Search = None, limit: Limit = None, cursor: Cursor = None
    ) -> list[PublicAiAgent]:
        """List agents"""
        data = await self.cli.get(
            f"{self.url}/agents",
            params=compact_dict(search=search, limit=limit, cursor=cursor),
        )
        return [PublicAiAgent(**a) for a in data]

    async def get_agent(self, agent_id: str) -> PublicAiAgent:
        """Get an agent"""
        data = await self.cli.get(f"{self.url}/agents/{agent_id}")
        return PublicAiAgent(**data)

    async def org_agents(
        self,
        *,
        enabled: Annotated[
            bool | None, Doc("Only the enabled, or only the disabled agents")
        ] = None,
        search: Search = None,
        limit: Limit = None,
        cursor: Cursor = None,
    ) -> list[AiAgent]:
        """List the agents of the organization"""
        data = await self.cli.get(
            f"{self.url}/org/agents",
            params=compact_dict(
                enabled=enabled, search=search, limit=limit, cursor=cursor
            ),
        )
        return [AiAgent(**a) for a in data]

    async def create_org_agent(self, **data: Any) -> AiAgent:
        """Create an agent"""
        payload = await self.cli.post(f"{self.url}/org/agents", json=data)
        return AiAgent(**payload)

    async def get_org_agent(self, agent_id: str) -> AiAgent:
        """Get an agent of the organization"""
        data = await self.cli.get(f"{self.url}/org/agents/{agent_id}")
        return AiAgent(**data)

    async def update_org_agent(self, agent_id: str, **data: Any) -> AiAgent:
        """Update an agent"""
        payload = await self.cli.patch(f"{self.url}/org/agents/{agent_id}", json=data)
        return AiAgent(**payload)

    async def org_agent_versions(
        self, agent_id: str, *, limit: Limit = None, cursor: Cursor = None
    ) -> list[AiAgentVersion]:
        """List agent versions"""
        data = await self.cli.get(
            f"{self.url}/org/agents/{agent_id}/versions",
            params=compact_dict(limit=limit, cursor=cursor),
        )
        return [AiAgentVersion(**v) for v in data]

    async def create_org_agent_version(
        self, agent_id: str, **data: Any
    ) -> AiAgentVersion:
        """Add an agent version"""
        payload = await self.cli.post(
            f"{self.url}/org/agents/{agent_id}/versions", json=data
        )
        return AiAgentVersion(**payload)

    async def set_org_agent_version(self, agent_id: str, version: int) -> AiAgent:
        """Set the current agent version"""
        payload = await self.cli.put(
            f"{self.url}/org/agents/{agent_id}/version", json=dict(version=version)
        )
        return AiAgent(**payload)

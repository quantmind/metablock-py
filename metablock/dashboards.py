from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from typing_extensions import Annotated, Doc

from .components import Manager
from .schema import Dashboard
from .utils import compact_dict


@dataclass
class Dashboards(Manager):
    """Manage the dashboards of the user"""

    path: ClassVar[str] = "dashboards"

    async def get_list(
        self,
        *,
        default: Annotated[bool | None, Doc("Filter by default dashboard")] = None,
    ) -> list[Dashboard]:
        """List dashboards"""
        data = await self.cli.get(self.url, params=compact_dict(default=default))
        return [Dashboard(**d) for d in data]

    async def create(self, **data: Any) -> Dashboard:
        """Create a dashboard"""
        payload = await self.cli.post(self.url, json=data)
        return Dashboard(**payload)

    async def get(self, dashboard_id_or_name: int | str) -> Dashboard:
        """Get a dashboard"""
        data = await self.cli.get(f"{self.url}/{dashboard_id_or_name}")
        return Dashboard(**data)

    async def update(self, dashboard_id_or_name: int | str, **data: Any) -> Dashboard:
        """Update a dashboard"""
        payload = await self.cli.patch(f"{self.url}/{dashboard_id_or_name}", json=data)
        return Dashboard(**payload)

    async def delete(self, dashboard_id_or_name: int | str) -> None:
        """Delete a dashboard"""
        await self.cli.delete(f"{self.url}/{dashboard_id_or_name}")

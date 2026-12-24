from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from typing_extensions import Annotated, Doc

from .components import Cursor, Limit, Manager, Search
from .schema import Extension, Space
from .utils import compact_dict


@dataclass
class Extensions(Manager):
    """Manage the publicly available extensions"""

    path: ClassVar[str] = "extensions"

    async def get_list(
        self,
        *,
        cursor: Cursor = None,
        name: Annotated[str | None, Doc("Extension name")] = None,
        search: Search = None,
        limit: Limit = None,
    ) -> list[Extension]:
        """Get a list of extensions"""
        data = await self.cli.get(
            self.url,
            params=compact_dict(name=name, search=search, cursor=cursor, limit=limit),
        )
        return [Extension(**e) for e in data]


@dataclass
class OrgExtensions(Manager):
    """Manage the extensions owned by the organization"""

    path: ClassVar[str] = "orgs-extensions"

    async def get_list(
        self,
        *,
        name: Annotated[str | None, Doc("Filter by extension name")] = None,
        search: Annotated[str | None, Doc("Search extensions")] = None,
        limit: Annotated[int | None, Doc("Maximum number of extensions")] = None,
        cursor: Annotated[str | None, Doc("Cursor for pagination")] = None,
        **kwargs: Any,
    ) -> list[Extension]:
        """Get a list of extensions owned by the organization"""
        data = await self.cli.get(
            self.url,
            params=compact_dict(name=name, search=search, limit=limit, cursor=cursor),
            **kwargs,
        )
        return [Extension(**e) for e in data]

    async def create(self, **data: Any) -> Extension:
        """Create a new extension in the organization"""
        payload = await self.cli.post(self.url, json=data)
        return Extension(**payload)

    async def get(self, extension_id: str) -> Extension:
        """Get an extension owned by the organization"""
        data = await self.cli.get(f"{self.url}/{extension_id}")
        return Extension(**data)

    async def spaces(
        self,
        extension_id: str,
        *,
        search: Search = None,
        cursor: Cursor = None,
        limit: Limit = None,
    ) -> list[Space]:
        """List the spaces of an extension owned by the organization"""
        data = await self.cli.get(
            f"{self.url}/{extension_id}/spaces",
            params=compact_dict(search=search, cursor=cursor, limit=limit),
        )
        return [Space(**s) for s in data]

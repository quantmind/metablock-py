from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from typing_extensions import Annotated, Doc

from .components import Cursor, Limit, Manager, Search
from .schema import Account, AccountStatus, ApiKey, Provider, ProviderKind
from .utils import compact_dict


@dataclass
class Providers(Manager):
    """List the providers accounts connect to"""

    path: ClassVar[str] = "providers"

    async def get_list(
        self,
        *,
        kind: Annotated[ProviderKind | None, Doc("Provider kind")] = None,
        search: Search = None,
        limit: Limit = None,
        cursor: Cursor = None,
    ) -> list[Provider]:
        """List providers"""
        data = await self.cli.get(
            self.url,
            params=compact_dict(kind=kind, search=search, limit=limit, cursor=cursor),
        )
        return [Provider(**p) for p in data]

    async def get(self, provider_id: str) -> Provider:
        """Get a provider"""
        data = await self.cli.get(f"{self.url}/{provider_id}")
        return Provider(**data)


@dataclass
class Accounts(Manager):
    """Manage the provider accounts and their api keys"""

    path: ClassVar[str] = "accounts"

    async def get_list(
        self,
        *,
        provider: Annotated[str | None, Doc("Provider id")] = None,
        status: Annotated[AccountStatus | None, Doc("Status")] = None,
        limit: Limit = None,
        cursor: Cursor = None,
    ) -> list[Account]:
        """List accounts"""
        data = await self.cli.get(
            self.url,
            params=compact_dict(
                provider=provider, status=status, limit=limit, cursor=cursor
            ),
        )
        return [Account(**a) for a in data]

    async def create(self, **data: Any) -> Account:
        """Create an account"""
        payload = await self.cli.post(self.url, json=data)
        return Account(**payload)

    async def get(self, account_id: int) -> Account:
        """Get an account"""
        data = await self.cli.get(f"{self.url}/{account_id}")
        return Account(**data)

    async def update(self, account_id: int, **data: Any) -> Account:
        """Update an account"""
        payload = await self.cli.patch(f"{self.url}/{account_id}", json=data)
        return Account(**payload)

    async def delete(self, account_id: int) -> None:
        """Delete an account"""
        await self.cli.delete(f"{self.url}/{account_id}")

    async def api_keys(self, account_id: int) -> list[ApiKey]:
        """List the api keys of an account"""
        data = await self.cli.get(f"{self.url}/{account_id}/api_keys")
        return [ApiKey(**k) for k in data]

    async def add_api_key(self, account_id: int, **data: Any) -> ApiKey:
        """Store an api key"""
        payload = await self.cli.put(f"{self.url}/{account_id}/api_keys", json=data)
        return ApiKey(**payload)

    async def delete_api_key(self, account_id: int, name: str) -> None:
        """Delete an api key"""
        await self.cli.delete(f"{self.url}/{account_id}/api_keys/{name}")

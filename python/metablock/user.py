from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from .components import Manager
from .schema import (
    ApiToken,
    LoginCode,
    MetablockPermission,
    OrgInvite,
    OrgMember,
    Session,
    User,
)


@dataclass
class Users(Manager):
    """Manage the authenticated user, its API tokens, sessions and invitations"""

    path: ClassVar[str] = "user"

    async def get(self, **kwargs: Any) -> User:
        """Get the user associated with the API token"""
        data = await self.cli.get(self.url, **kwargs)
        return User(**data)

    async def update(self, **data: Any) -> User:
        """Update the authenticated user"""
        payload = await self.cli.patch(self.url, json=data)
        return User(**payload)

    async def orgs(self, **kwargs: Any) -> list[OrgMember]:
        """List the organizations the user belongs to"""
        data = await self.cli.get(f"{self.url}/orgs", **kwargs)
        return [OrgMember(**o) for o in data]

    async def permissions(self, org_id_or_name: str) -> list[MetablockPermission]:
        """Get the permissions of the user in an organization"""
        data = await self.cli.get(f"{self.url}/orgs/{org_id_or_name}/permissions")
        return [MetablockPermission(p) for p in data]

    async def tokens(self, **kwargs: Any) -> list[ApiToken]:
        """List the user API tokens"""
        data = await self.cli.get(f"{self.url}/tokens", **kwargs)
        return [ApiToken(**t) for t in data]

    async def create_token(self, **data: Any) -> ApiToken:
        """Create a new API token for the user"""
        payload = await self.cli.post(f"{self.url}/tokens", json=data)
        return ApiToken(**payload)

    async def delete_token(self, token_id: str) -> None:
        """Delete one of the user API tokens"""
        await self.cli.delete(f"{self.url}/tokens/{token_id}")

    async def approve_login(self, **data: Any) -> LoginCode:
        """Approve a command line login"""
        payload = await self.cli.post(f"{self.url}/logins", json=data)
        return LoginCode(**payload)

    async def sessions(self) -> list[Session]:
        """List the user sessions"""
        data = await self.cli.get(f"{self.url}/sessions")
        return [Session(**s) for s in data]

    async def delete_session(self, session_id: str) -> None:
        """Close one of the user sessions"""
        await self.cli.delete(f"{self.url}/sessions/{session_id}")

    async def invites(self) -> list[OrgInvite]:
        """List the invitations addressed to the user"""
        data = await self.cli.get(f"{self.url}/invites")
        return [OrgInvite(**i) for i in data]

    async def get_invite(self, token: str) -> OrgInvite:
        """Read an invitation by its token"""
        data = await self.cli.get(f"{self.cli.url}/invites/{token}")
        return OrgInvite(**data)

    async def accept_invite(self, token: str) -> OrgInvite:
        """Accept an invitation"""
        data = await self.cli.post(f"{self.url}/invites/{token}/accept")
        return OrgInvite(**data)

    async def decline_invite(self, token: str) -> OrgInvite:
        """Decline an invitation"""
        data = await self.cli.post(f"{self.url}/invites/{token}/decline")
        return OrgInvite(**data)

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, ClassVar

from typing_extensions import Annotated, Doc

from .components import Cursor, Limit, Manager, Search
from .schema import (
    JWT,
    AccountStatus,
    AppIdentity,
    InviteStatus,
    Org,
    OrgApp,
    OrgInvite,
    OrgMember,
)
from .schema import OrgRoleNamedPermissionsMetablockPermission as OrgRole
from .utils import compact_dict


@dataclass
class Orgs(Manager):
    """Manage organizations, their members, apps, roles and invitations"""

    path: ClassVar[str] = "orgs"

    async def get(self, org_id_or_name: str) -> Org:
        """Get an organization by name or id"""
        data = await self.cli.get(f"{self.url}/{org_id_or_name}")
        return Org(**data)

    async def create(self, **data: Any) -> Org:
        """Create a new organization"""
        payload = await self.cli.post(self.url, json=data)
        return Org(**payload)

    async def update(self, org_id_or_name: str, **data: Any) -> Org:
        """Update an organization by name or id"""
        payload = await self.cli.patch(f"{self.url}/{org_id_or_name}", json=data)
        return Org(**payload)

    async def members(
        self,
        org_id_or_name: str,
        *,
        role: Annotated[str | None, Doc("Filter by role name")] = None,
        status: Annotated[
            AccountStatus | None, Doc("Filter by member account status")
        ] = None,
        search: Search = None,
        cursor: Cursor = None,
        limit: Limit = None,
    ) -> list[OrgMember]:
        """Retrieve the members of an organization"""
        data = await self.cli.get(
            f"{self.url}/{org_id_or_name}/members",
            params=compact_dict(
                role=role, status=status, search=search, cursor=cursor, limit=limit
            ),
        )
        return [OrgMember(**m) for m in data]

    async def apps(
        self,
        org_id_or_name: str,
        *,
        role: Annotated[str | None, Doc("Filter by role name")] = None,
        status: Annotated[
            AccountStatus | None, Doc("Filter by member account status")
        ] = None,
        search: Search = None,
        cursor: Cursor = None,
        limit: Limit = None,
    ) -> list[OrgApp]:
        """Retrieve the apps of an organization"""
        data = await self.cli.get(
            f"{self.url}/{org_id_or_name}/apps",
            params=compact_dict(
                role=role, status=status, search=search, cursor=cursor, limit=limit
            ),
        )
        return [OrgApp(**a) for a in data]

    async def create_app(self, org_id_or_name: str, **data: Any) -> OrgApp:
        """Create an organization app"""
        payload = await self.cli.post(f"{self.url}/{org_id_or_name}/apps", json=data)
        return OrgApp(**payload)

    async def get_app(self, org_id_or_name: str, app_id: str) -> OrgApp:
        """Retrieve an organization app"""
        data = await self.cli.get(f"{self.url}/{org_id_or_name}/apps/{app_id}")
        return OrgApp(**data)

    async def delete_app(self, org_id_or_name: str, app_id: str) -> None:
        """Delete an organization app"""
        await self.cli.delete(f"{self.url}/{org_id_or_name}/apps/{app_id}")

    async def app_identities(
        self, org_id_or_name: str, app_id: str
    ) -> list[AppIdentity]:
        """Retrieve the identities of an organization app"""
        data = await self.cli.get(
            f"{self.url}/{org_id_or_name}/apps/{app_id}/identities"
        )
        return [AppIdentity(**i) for i in data]

    async def create_app_identity(
        self, org_id_or_name: str, app_id: str, **data: Any
    ) -> AppIdentity:
        """Add an identity to an organization app"""
        payload = await self.cli.post(
            f"{self.url}/{org_id_or_name}/apps/{app_id}/identities", json=data
        )
        return AppIdentity(**payload)

    async def delete_app_identity(
        self, org_id_or_name: str, app_id: str, identity_id: str
    ) -> None:
        """Remove an identity of an organization app"""
        await self.cli.delete(
            f"{self.url}/{org_id_or_name}/apps/{app_id}/identities/{identity_id}"
        )

    async def upload_logo(self, org_id_or_name: str, file_path: str | Path) -> Org:
        """Upload the organization logo"""
        p = Path(file_path)
        data = await self.cli.post(
            f"{self.url}/{org_id_or_name}/logo",
            files=dict(file=(p.name, p.read_bytes())),
        )
        return Org(**data)

    async def roles(self, org_id_or_name: str) -> list[OrgRole]:
        """Get a list of roles in the organization"""
        data = await self.cli.get(f"{self.url}/{org_id_or_name}/roles")
        return [OrgRole(**r) for r in data]

    async def create_role(self, org_id_or_name: str, **data: Any) -> OrgRole:
        """Create a new role in the organization"""
        payload = await self.cli.post(f"{self.url}/{org_id_or_name}/roles", json=data)
        return OrgRole(**payload)

    async def get_role(self, org_id_or_name: str, role_id_or_name: str) -> OrgRole:
        """Get a role by id or name"""
        data = await self.cli.get(
            f"{self.url}/{org_id_or_name}/roles/{role_id_or_name}"
        )
        return OrgRole(**data)

    async def update_role(
        self, org_id_or_name: str, role_id_or_name: str, **data: Any
    ) -> OrgRole:
        """Update a role by id or name"""
        payload = await self.cli.patch(
            f"{self.url}/{org_id_or_name}/roles/{role_id_or_name}", json=data
        )
        return OrgRole(**payload)

    async def delete_role(self, org_id_or_name: str, role_id_or_name: str) -> None:
        """Delete a role by id or name"""
        await self.cli.delete(f"{self.url}/{org_id_or_name}/roles/{role_id_or_name}")

    async def invites(
        self,
        org_id_or_name: str,
        *,
        status: Annotated[
            InviteStatus | None, Doc("Filter by invitation status")
        ] = None,
        search: Search = None,
        cursor: Cursor = None,
        limit: Limit = None,
    ) -> list[OrgInvite]:
        """Retrieve the invitations of an organization"""
        data = await self.cli.get(
            f"{self.url}/{org_id_or_name}/invites",
            params=compact_dict(
                status=status, search=search, cursor=cursor, limit=limit
            ),
        )
        return [OrgInvite(**i) for i in data]

    async def create_invite(self, org_id_or_name: str, **data: Any) -> OrgInvite:
        """Invite someone to join the organization"""
        payload = await self.cli.post(f"{self.url}/{org_id_or_name}/invites", json=data)
        return OrgInvite(**payload)

    async def delete_invite(self, org_id_or_name: str, invite_id: str) -> None:
        """Revoke an invitation"""
        await self.cli.delete(f"{self.url}/{org_id_or_name}/invites/{invite_id}")


@dataclass
class Identity(Manager):
    """Sign in an organization app with the token of an identity provider"""

    path: ClassVar[str] = "identity"

    async def create_token(self, **data: Any) -> JWT:
        """Exchange an identity token for a session"""
        payload = await self.cli.post(f"{self.url}/token", json=data)
        return JWT(**payload)

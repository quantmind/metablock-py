from __future__ import annotations

import os
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, ClassVar

from httpx2 import URL

from .components import Manager
from .schema import JWT, ApiToken

if TYPE_CHECKING:  # pragma: no cover
    from .client import Metablock

IDENTITY_AUDIENCE = "api.metablock.io"


@dataclass
class Identity(Manager):
    """Get a session or an API token without being signed in"""

    path: ClassVar[str] = "identity"

    async def exchange_token(self, token: str) -> JWT:
        """Exchange an identity token for a session"""
        payload = await self.cli.post(f"{self.url}/token", json=dict(token=token))
        return JWT(**payload)

    async def exchange_login_code(self, **data: Any) -> ApiToken:
        """Exchange a login code for an API token"""
        payload = await self.cli.post(f"{self.url}/login", json=data)
        return ApiToken(**payload)


def has_github_identity() -> bool:
    """True in a GitHub Actions job with the `id-token: write` permission"""
    return bool(
        os.getenv("ACTIONS_ID_TOKEN_REQUEST_URL")
        and os.getenv("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    )


async def github_session(cli: Metablock) -> str:
    """Session of the app which has the GitHub Actions job as an identity

    GitHub issues a token to the job, and the API exchanges it for a session
    which lasts one hour.
    """
    session = cli.get_session()
    response = await session.get(
        # params would replace the query the URL already has
        URL(os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]).copy_merge_params(
            dict(audience=IDENTITY_AUDIENCE)
        ),
        headers=dict(
            authorization=f"Bearer {os.environ['ACTIONS_ID_TOKEN_REQUEST_TOKEN']}"
        ),
    )
    token = (await cli.handle_response(response))["value"]
    response = await session.post(
        f"{cli.url}/identity/token",
        headers={"user-agent": cli.user_agent},
        json=dict(token=token),
    )
    return (await cli.handle_response(response))["jwt"]

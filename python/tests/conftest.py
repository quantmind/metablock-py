import asyncio
import os

import pytest

from metablock import Metablock
from metablock.schema import Org

# the organization and the space the tests act within
ORG = "quantmind"
SPACE = "quantmind-client-tests"
# html block the ship test deploys to
SHIP_BLOCK = "clients-test"


@pytest.fixture(scope="session")
def live() -> None:
    """Skip the tests which call the API when there is no token

    GitHub Actions has none, it signs in with the identity of the job. Remove this
    fixture to run them there again, once the space of the tests is available and the
    gateway accepts a session on the `/ai` and `/dashboards` routes.
    """
    if not os.getenv("METABLOCK_API_TOKEN"):
        pytest.skip("the tests which call the API need METABLOCK_API_TOKEN")


@pytest.fixture(scope="module")
async def cli(live: None):
    async with Metablock() as client:
        # most endpoints now require the organization the request acts within
        org = await client.orgs.get(ORG)
        client.org_id = org.id
        yield client


@pytest.fixture
def invalid_headers(cli):
    # the cookie replaces the session of a client signed in with an identity
    return {cli.auth_key_name: "invalid", "cookie": f"{cli.session_cookie_name}=no"}


@pytest.fixture(scope="module")
async def org(cli: Metablock) -> Org:
    return await cli.orgs.get(ORG)


@pytest.fixture(scope="module")
def org_id(live: None) -> str:
    """Organization id for the sync CLI tests, which cannot use async fixtures"""

    async def get_org_id() -> str:
        async with Metablock() as client:
            org = await client.orgs.get(ORG)
            return org.id

    return asyncio.run(get_org_id())


@pytest.fixture(scope="module")
def space() -> str:
    return SPACE


@pytest.fixture
def ship_block_id(org_id: str) -> str:
    """Id of the html block to ship to, the test is skipped without it"""

    async def get_block_id() -> str | None:
        async with Metablock(org_id=org_id) as client:
            blocks = await client.spaces.blocks(SPACE, name=SHIP_BLOCK)
            return next((b.id for b in blocks if b.name == SHIP_BLOCK), None)

    if block_id := asyncio.run(get_block_id()):
        return block_id
    pytest.skip(f"space {SPACE} has no {SHIP_BLOCK} block")

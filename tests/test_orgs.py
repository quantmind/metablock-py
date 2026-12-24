import pytest

from metablock import Metablock
from metablock.schema import Org

pytestmark = pytest.mark.asyncio(loop_scope="module")


async def test_get_org(cli: Metablock, org: Org) -> None:
    assert org.id
    assert org.short_name == "metablock"


async def test_org_roles(cli: Metablock, org: Org) -> None:
    roles = await cli.orgs.roles(org.id)
    assert isinstance(roles, list)


async def test_get_org_role(cli: Metablock, org: Org) -> None:
    roles = await cli.orgs.roles(org.id)
    if not roles:
        pytest.skip("organization has no roles")
    role = await cli.orgs.get_role(org.id, roles[0].id)
    assert role.id == roles[0].id


async def test_list_extensions(cli: Metablock) -> None:
    extensions = await cli.extensions.get_list()
    assert isinstance(extensions, list)


async def test_user_tokens(cli: Metablock) -> None:
    tokens = await cli.user.tokens()
    assert isinstance(tokens, list)


async def test_org_members(cli: Metablock, org: Org) -> None:
    members = await cli.orgs.members(org.id)
    assert isinstance(members, list)


async def test_org_apps(cli: Metablock, org: Org) -> None:
    apps = await cli.orgs.apps(org.id)
    assert isinstance(apps, list)


async def test_get_org_app(cli: Metablock, org: Org) -> None:
    apps = await cli.orgs.apps(org.id)
    if not apps:
        pytest.skip("organization has no apps")
    app = await cli.orgs.get_app(org.id, apps[0].app_id)
    assert app.app_id == apps[0].app_id


async def test_org_app_identities(cli: Metablock, org: Org) -> None:
    apps = await cli.orgs.apps(org.id)
    if not apps:
        pytest.skip("organization has no apps")
    identities = await cli.orgs.app_identities(org.id, apps[0].app_id)
    assert isinstance(identities, list)


async def test_org_invites(cli: Metablock, org: Org) -> None:
    invites = await cli.orgs.invites(org.id)
    assert isinstance(invites, list)


async def test_user_permissions(cli: Metablock, org: Org) -> None:
    permissions = await cli.user.permissions(org.id)
    assert isinstance(permissions, list)


async def test_user_sessions(cli: Metablock) -> None:
    sessions = await cli.user.sessions()
    assert isinstance(sessions, list)


async def test_user_invites(cli: Metablock) -> None:
    invites = await cli.user.invites()
    assert isinstance(invites, list)

import pytest

from metablock import Metablock, MetablockResponseError

pytestmark = pytest.mark.asyncio(loop_scope="module")


async def test_list_spaces(cli: Metablock) -> None:
    spaces = await cli.spaces.get_list()
    assert spaces


async def test_get_space(cli: Metablock) -> None:
    spaces = await cli.spaces.get_list()
    space = await cli.spaces.get(spaces[0].id)
    assert space.id == spaces[0].id


async def test_list_spaces_401(cli: Metablock, invalid_headers: dict) -> None:
    with pytest.raises(MetablockResponseError) as exc:
        await cli.spaces.get_list(headers=invalid_headers)
    assert exc.value.status == 401


async def test_get_space_extensions(cli: Metablock) -> None:
    spaces = await cli.spaces.get_list()
    extensions = await cli.spaces.extensions(spaces[0].id)
    assert isinstance(extensions, list)


async def test_list_org_extensions(cli: Metablock) -> None:
    extensions = await cli.org_extensions.get_list()
    assert isinstance(extensions, list)


async def test_get_org_extension(cli: Metablock) -> None:
    extensions = await cli.org_extensions.get_list()
    if not extensions:
        pytest.skip("organization has no extensions")
    extension = await cli.org_extensions.get(extensions[0].id)
    assert extension.id == extensions[0].id


async def test_org_extension_spaces(cli: Metablock) -> None:
    extensions = await cli.org_extensions.get_list()
    if not extensions:
        pytest.skip("organization has no extensions")
    spaces = await cli.org_extensions.spaces(extensions[0].id)
    assert isinstance(spaces, list)


async def test_space_extension_blocks(cli: Metablock) -> None:
    spaces = await cli.spaces.get_list()
    extensions = await cli.spaces.extensions(spaces[0].id)
    if not extensions:
        pytest.skip("space has no extensions")
    blocks = await cli.spaces.extension_blocks(spaces[0].id, extensions[0].name)
    assert isinstance(blocks, list)


async def test_space_verification(cli: Metablock) -> None:
    spaces = await cli.spaces.get_list()
    verification = await cli.spaces.verification(spaces[0].id)
    assert verification.domain == spaces[0].domain
    assert verification.domain_status == spaces[0].domain_status


async def test_space_records(cli: Metablock) -> None:
    spaces = await cli.spaces.get_list()
    if not spaces[0].hosted:
        pytest.skip("space is not hosted, it has no DNS records")
    records = await cli.spaces.records(spaces[0].id)
    assert isinstance(records, list)

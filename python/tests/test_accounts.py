import pytest

from metablock import Metablock

pytestmark = pytest.mark.asyncio(loop_scope="module")


async def test_list_providers(cli: Metablock) -> None:
    providers = await cli.providers.get_list()
    assert isinstance(providers, list)


async def test_get_provider(cli: Metablock) -> None:
    providers = await cli.providers.get_list()
    if not providers:
        pytest.skip("no providers")
    provider = await cli.providers.get(providers[0].id)
    assert provider.id == providers[0].id

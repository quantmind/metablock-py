import pytest

from metablock import Metablock

pytestmark = pytest.mark.asyncio(loop_scope="module")


async def test_list_countries(cli: Metablock) -> None:
    countries = await cli.countries.get_list(alpha_2="GB")
    assert isinstance(countries, list)

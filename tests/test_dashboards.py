import pytest

from metablock import Metablock

pytestmark = pytest.mark.asyncio(loop_scope="module")


async def test_list_dashboards(cli: Metablock) -> None:
    dashboards = await cli.dashboards.get_list()
    assert isinstance(dashboards, list)


async def test_get_dashboard(cli: Metablock) -> None:
    dashboards = await cli.dashboards.get_list()
    if not dashboards:
        pytest.skip("user has no dashboards")
    dashboard = await cli.dashboards.get(dashboards[0].id)
    assert dashboard.id == dashboards[0].id

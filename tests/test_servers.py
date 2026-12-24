from datetime import UTC, datetime, timedelta

import pytest

from metablock import Metablock
from metablock.schema import AppKind

pytestmark = pytest.mark.asyncio(loop_scope="module")


async def test_list_instance_types(cli: Metablock) -> None:
    instance_types = await cli.instance_types.get_list()
    assert isinstance(instance_types, list)


async def test_list_servers(cli: Metablock) -> None:
    servers = await cli.servers.get_list()
    assert isinstance(servers, list)


async def test_get_server(cli: Metablock) -> None:
    servers = await cli.servers.get_list()
    if not servers:
        pytest.skip("organization has no servers")
    server = await cli.servers.get(servers[0].id)
    assert server.id == servers[0].id


async def test_server_instances(cli: Metablock) -> None:
    servers = await cli.servers.get_list()
    if not servers:
        pytest.skip("organization has no servers")
    instances = await cli.servers.instances(servers[0].id)
    assert isinstance(instances, list)


async def test_server_instances_history(cli: Metablock) -> None:
    servers = await cli.servers.get_list()
    if not servers:
        pytest.skip("organization has no servers")
    instances = await cli.servers.instances(servers[0].id)
    created = [instance.created for instance in instances]
    assert created == sorted(created, reverse=True)
    for instance in instances:
        assert isinstance(instance.launch_cause, str)
        assert isinstance(instance.terminate_cause, str)
        if instance.terminated is None:
            assert not instance.terminate_cause


async def test_server_metrics(cli: Metablock) -> None:
    servers = await cli.servers.get_list()
    if not servers:
        pytest.skip("organization has no servers")
    end = datetime.now(UTC)
    metrics = await cli.servers.metrics(
        servers[0].id, start=end - timedelta(hours=2), end=end
    )
    assert isinstance(metrics, list)


async def test_server_apps(cli: Metablock) -> None:
    servers = await cli.servers.get_list()
    if not servers:
        pytest.skip("organization has no servers")
    apps = await cli.servers.apps(servers[0].id)
    assert isinstance(apps, list)


async def first_app_id(cli: Metablock, kind: AppKind | None = None) -> str:
    for server in await cli.servers.get_list():
        for app in await cli.servers.apps(server.id):
            if kind is None or app.kind == kind:
                return app.id
    pytest.skip(f"organization has no {kind or ''} applications")


async def test_get_app(cli: Metablock) -> None:
    app_id = await first_app_id(cli)
    app = await cli.apps.get(app_id)
    assert app.id == app_id


async def test_app_deployments(cli: Metablock) -> None:
    app_id = await first_app_id(cli)
    deployments = await cli.apps.deployments(app_id)
    assert isinstance(deployments, list)


async def test_get_deployment(cli: Metablock) -> None:
    app_id = await first_app_id(cli)
    deployments = await cli.apps.deployments(app_id)
    if not deployments:
        pytest.skip("application has no deployments")
    deployment = await cli.deployments.get(deployments[0].id)
    assert deployment.id == deployments[0].id


async def test_app_jobs(cli: Metablock) -> None:
    app_id = await first_app_id(cli, AppKind.job)
    jobs = await cli.apps.jobs(app_id)
    assert isinstance(jobs, list)


async def test_get_app_job(cli: Metablock) -> None:
    app_id = await first_app_id(cli, AppKind.job)
    jobs = await cli.apps.jobs(app_id)
    if not jobs:
        pytest.skip("application has no jobs")
    job = await cli.apps.get_job(app_id, jobs[0].id)
    assert job.id == jobs[0].id


async def test_app_logs(cli: Metablock) -> None:
    app_id = await first_app_id(cli)
    logs = await cli.apps.logs(app_id, limit=10)
    assert isinstance(logs, list)


async def test_list_peerings(cli: Metablock) -> None:
    peerings = await cli.peerings.get_list()
    assert isinstance(peerings, list)


async def test_get_peering(cli: Metablock) -> None:
    peerings = await cli.peerings.get_list()
    if not peerings:
        pytest.skip("organization has no peerings")
    peering = await cli.peerings.get(peerings[0].id)
    assert peering.id == peerings[0].id


async def test_list_file_systems(cli: Metablock) -> None:
    file_systems = await cli.file_systems.get_list()
    assert isinstance(file_systems, list)


async def test_get_file_system(cli: Metablock) -> None:
    file_systems = await cli.file_systems.get_list()
    if not file_systems:
        pytest.skip("organization has no file systems")
    file_system = await cli.file_systems.get(file_systems[0].id)
    assert file_system.id == file_systems[0].id

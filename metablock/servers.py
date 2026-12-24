from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, ClassVar

from typing_extensions import Annotated, Doc

from .components import Manager
from .schema import (
    AppDeployment,
    AppJob,
    AppLogLine,
    FileSystem,
    InstanceMetrics,
    InstanceTypeSpec,
    Peering,
    Server,
    ServerApp,
    ServerInstance,
    Zone,
)
from .utils import compact_dict


@dataclass
class InstanceTypes(Manager):
    """List the instance types a server can run on"""

    path: ClassVar[str] = "instance-types"

    async def get_list(self) -> list[InstanceTypeSpec]:
        """List instance types"""
        data = await self.cli.get(self.url)
        return [InstanceTypeSpec(**i) for i in data]


@dataclass
class Servers(Manager):
    """Manage servers, their instances and their applications"""

    path: ClassVar[str] = "servers"

    async def get_list(
        self,
        *,
        zone: Annotated[Zone | None, Doc("Only servers of this zone")] = None,
    ) -> list[Server]:
        """List servers"""
        data = await self.cli.get(self.url, params=compact_dict(zone=zone))
        return [Server(**s) for s in data]

    async def create(self, **data: Any) -> Server:
        """Create a server"""
        payload = await self.cli.post(self.url, json=data)
        return Server(**payload)

    async def get(self, server_id_or_name: str) -> Server:
        """Get a server"""
        data = await self.cli.get(f"{self.url}/{server_id_or_name}")
        return Server(**data)

    async def update(self, server_id_or_name: str, **data: Any) -> Server:
        """Update a server"""
        payload = await self.cli.patch(f"{self.url}/{server_id_or_name}", json=data)
        return Server(**payload)

    async def delete(self, server_id_or_name: str) -> None:
        """Delete a server"""
        await self.cli.delete(f"{self.url}/{server_id_or_name}")

    async def instances(self, server_id_or_name: str) -> list[ServerInstance]:
        """List server instances"""
        data = await self.cli.get(f"{self.url}/{server_id_or_name}/instances")
        return [ServerInstance(**i) for i in data]

    async def metrics(
        self,
        server_id_or_name: str,
        *,
        start: Annotated[
            datetime | None,
            Doc("Start of the metrics, one hour before `end` by default"),
        ] = None,
        end: Annotated[
            datetime | None, Doc("End of the metrics, now by default")
        ] = None,
    ) -> list[InstanceMetrics]:
        """Read the server metrics"""
        data = await self.cli.get(
            f"{self.url}/{server_id_or_name}/metrics",
            params=compact_dict(
                start=start.isoformat() if start else None,
                end=end.isoformat() if end else None,
            ),
        )
        return [InstanceMetrics(**m) for m in data]

    async def apps(self, server_id_or_name: str) -> list[ServerApp]:
        """List applications"""
        data = await self.cli.get(f"{self.url}/{server_id_or_name}/apps")
        return [ServerApp(**a) for a in data]

    async def create_app(self, server_id_or_name: str, **data: Any) -> ServerApp:
        """Create an application"""
        payload = await self.cli.post(f"{self.url}/{server_id_or_name}/apps", json=data)
        return ServerApp(**payload)


@dataclass
class Apps(Manager):
    """Manage applications, their deployments, jobs and logs"""

    path: ClassVar[str] = "apps"

    async def get(self, app_id: str) -> ServerApp:
        """Get an application"""
        data = await self.cli.get(f"{self.url}/{app_id}")
        return ServerApp(**data)

    async def update(self, app_id: str, **data: Any) -> ServerApp:
        """Update an application"""
        payload = await self.cli.patch(f"{self.url}/{app_id}", json=data)
        return ServerApp(**payload)

    async def delete(self, app_id: str) -> None:
        """Delete an application"""
        await self.cli.delete(f"{self.url}/{app_id}")

    async def deployments(self, app_id: str) -> list[AppDeployment]:
        """List deployments"""
        data = await self.cli.get(f"{self.url}/{app_id}/deployments")
        return [AppDeployment(**d) for d in data]

    async def create_deployment(self, app_id: str, **data: Any) -> AppDeployment:
        """Create a deployment"""
        payload = await self.cli.post(f"{self.url}/{app_id}/deployments", json=data)
        return AppDeployment(**payload)

    async def jobs(self, app_id: str) -> list[AppJob]:
        """List jobs"""
        data = await self.cli.get(f"{self.url}/{app_id}/jobs")
        return [AppJob(**j) for j in data]

    async def create_job(self, app_id: str, **data: Any) -> AppJob:
        """Start a job"""
        payload = await self.cli.post(f"{self.url}/{app_id}/jobs", json=data)
        return AppJob(**payload)

    async def get_job(self, app_id: str, job_id: str) -> AppJob:
        """Get a job"""
        data = await self.cli.get(f"{self.url}/{app_id}/jobs/{job_id}")
        return AppJob(**data)

    async def delete_job(self, app_id: str, job_id: str) -> None:
        """Stop a job"""
        await self.cli.delete(f"{self.url}/{app_id}/jobs/{job_id}")

    async def logs(
        self,
        app_id: str,
        *,
        limit: Annotated[int | None, Doc("Maximum number of lines")] = None,
        before: Annotated[
            datetime | None, Doc("Only the lines written before this time")
        ] = None,
    ) -> list[AppLogLine]:
        """Read the logs"""
        data = await self.cli.get(
            f"{self.url}/{app_id}/logs",
            params=compact_dict(
                limit=limit, before=before.isoformat() if before else None
            ),
        )
        return [AppLogLine(**line) for line in data]


@dataclass
class Deployments(Manager):
    """Read the deployments of applications"""

    path: ClassVar[str] = "deployments"

    async def get(self, deployment_id: str) -> AppDeployment:
        """Get a deployment"""
        data = await self.cli.get(f"{self.url}/{deployment_id}")
        return AppDeployment(**data)


@dataclass
class Peerings(Manager):
    """Manage the network peerings of the organization"""

    path: ClassVar[str] = "peerings"

    async def get_list(self) -> list[Peering]:
        """List peerings"""
        data = await self.cli.get(self.url)
        return [Peering(**p) for p in data]

    async def create(self, **data: Any) -> Peering:
        """Create a peering"""
        payload = await self.cli.post(self.url, json=data)
        return Peering(**payload)

    async def get(self, peering_id: str) -> Peering:
        """Get a peering"""
        data = await self.cli.get(f"{self.url}/{peering_id}")
        return Peering(**data)

    async def delete(self, peering_id: str) -> None:
        """Delete a peering"""
        await self.cli.delete(f"{self.url}/{peering_id}")


@dataclass
class FileSystems(Manager):
    """Manage file systems and their attachment to servers"""

    path: ClassVar[str] = "file-systems"

    async def get_list(
        self,
        *,
        zone: Annotated[Zone | None, Doc("Only file systems of this zone")] = None,
    ) -> list[FileSystem]:
        """List file systems"""
        data = await self.cli.get(self.url, params=compact_dict(zone=zone))
        return [FileSystem(**f) for f in data]

    async def create(self, **data: Any) -> FileSystem:
        """Create a file system"""
        payload = await self.cli.post(self.url, json=data)
        return FileSystem(**payload)

    async def get(self, file_system_id_or_name: str) -> FileSystem:
        """Get a file system"""
        data = await self.cli.get(f"{self.url}/{file_system_id_or_name}")
        return FileSystem(**data)

    async def update(self, file_system_id_or_name: str, **data: Any) -> FileSystem:
        """Attach or detach a file system"""
        payload = await self.cli.patch(
            f"{self.url}/{file_system_id_or_name}", json=data
        )
        return FileSystem(**payload)

    async def delete(self, file_system_id_or_name: str) -> None:
        """Delete a file system"""
        await self.cli.delete(f"{self.url}/{file_system_id_or_name}")

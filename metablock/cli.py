import asyncio
import hashlib
import json
import os
from pathlib import Path

import click
import jinja2
import yaml

from metablock import Metablock, __version__
from metablock.identity import has_github_identity
from metablock.utils import temp_zipfile

METABLOCK_SPACE = os.environ.get("METABLOCK_SPACE", "")
METABLOCK_ENV = os.environ.get("METABLOCK_ENV", "prod")
METABLOCK_NAME = os.environ.get("METABLOCK_NAME", "shipped from metablock-py")
METABLOCK_BLOCK_ID = os.environ.get("METABLOCK_BLOCK_ID", "")
METABLOCK_SERVER = os.environ.get("METABLOCK_SERVER", "")
METABLOCK_TAG = os.environ.get("METABLOCK_TAG", "")
METABLOCK_API_TOKEN = os.environ.get("METABLOCK_API_TOKEN", "")
METABLOCK_ORG_ID = os.environ.get("METABLOCK_ORG_ID", "")
METABLOCK_API_TIMEOUT = int(os.environ.get("METABLOCK_API_TIMEOUT", "60"))
# environment variable of an application holding the hash of its secrets file
SECRETS_HASH = "METABLOCK_SECRETS_HASH"


def manifest(file_path: Path, params: dict) -> str:
    env = jinja2.Environment()
    template = env.from_string(file_path.read_text())
    return template.render(**params)


def block_config(config: dict) -> dict:
    """The body of a block from its manifest

    Blocks no longer have an upstream, every route has its own: an `upstream`
    at the top of the manifest is the upstream of the routes which set none
    """
    config = dict(config)
    upstream = config.pop("upstream", None)
    if upstream and config.get("routes"):
        config["routes"] = [
            route if route.get("upstream") else {**route, "upstream": upstream}
            for route in config["routes"]
        ]
    return config


def check_credentials(token: str) -> None:
    """Abort with no API token and no GitHub Actions identity to sign in with"""
    if not token and not has_github_identity():
        click.echo("metablock API token is required", err=True)
        raise click.Abort()


@click.group()
@click.version_option(version=__version__)
def main() -> None:
    pass


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option(
    "--space",
    "space_name",
    help="Space name",
    default=METABLOCK_SPACE,
    show_default=True,
)
@click.option(
    "--token",
    help="metablock API token",
    default=METABLOCK_API_TOKEN,
)
@click.option(
    "--org",
    "org_id",
    help="metablock organization id the request acts within",
    default=METABLOCK_ORG_ID,
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Do not apply changes, just show what would be done",
)
def apply(path: str, space_name: str, token: str, org_id: str, dry_run: bool) -> None:
    """Apply metablock manifest to a metablock space"""
    asyncio.run(
        _apply(
            path,
            space_name or METABLOCK_SPACE,
            token or METABLOCK_API_TOKEN,
            org_id or METABLOCK_ORG_ID,
            dry_run=dry_run,
        )
    )


@main.command()
@click.argument("path", type=click.Path(exists=True))
@click.option(
    "--env",
    help="Environment to ship to",
    type=click.Choice(["prod", "stage"]),
    default=METABLOCK_ENV,
    show_default=True,
)
@click.option(
    "--block-id",
    help="Block ID",
    default=METABLOCK_BLOCK_ID,
    show_default=True,
)
@click.option(
    "--name",
    help="Optional deployment name",
    default=METABLOCK_NAME,
    show_default=True,
)
@click.option(
    "--token",
    help="metablock API token",
    default=METABLOCK_API_TOKEN,
)
@click.option(
    "--org",
    "org_id",
    help="metablock organization id the request acts within",
    default=METABLOCK_ORG_ID,
)
@click.option(
    "--timeout",
    help="Timeout in seconds for the upload request",
    type=int,
    default=METABLOCK_API_TIMEOUT,
    show_default=True,
)
def ship(
    path: str,
    env: str,
    block_id: str,
    name: str,
    token: str,
    org_id: str,
    timeout: int,
) -> None:
    """Deploy a new version of an html block"""
    asyncio.run(
        _ship(
            path,
            env or METABLOCK_ENV,
            block_id or METABLOCK_BLOCK_ID,
            name or METABLOCK_NAME,
            token or METABLOCK_API_TOKEN,
            org_id or METABLOCK_ORG_ID,
            timeout or METABLOCK_API_TIMEOUT,
        )
    )


@main.command()
@click.argument("path", type=click.Path(exists=True, dir_okay=False))
@click.option(
    "--server",
    help="Server id or name",
    default=METABLOCK_SERVER,
    show_default=True,
)
@click.option(
    "--tag",
    help="Image tag to deploy",
    default=METABLOCK_TAG,
    show_default=True,
)
@click.option(
    "--name",
    help="Optional deployment name",
    default=METABLOCK_NAME,
    show_default=True,
)
@click.option(
    "--token",
    help="metablock API token",
    default=METABLOCK_API_TOKEN,
)
@click.option(
    "--org",
    "org_id",
    help="metablock organization id the request acts within",
    default=METABLOCK_ORG_ID,
)
@click.option(
    "--secrets",
    "secrets_path",
    help="File with the secrets of the application, encrypted with sops",
    type=click.Path(exists=True, dir_okay=False),
)
@click.option(
    "--dry-run",
    is_flag=True,
    help="Do not deploy, just show the application manifest",
)
def deploy(
    path: str,
    server: str,
    tag: str,
    name: str,
    token: str,
    org_id: str,
    secrets_path: str | None,
    dry_run: bool,
) -> None:
    """Deploy a tag of an application to a server, from its manifest

    The application is named after the manifest file and is created when the
    server does not have it yet
    """
    asyncio.run(
        _deploy(
            path,
            server or METABLOCK_SERVER,
            tag or METABLOCK_TAG,
            name or METABLOCK_NAME,
            token or METABLOCK_API_TOKEN,
            org_id or METABLOCK_ORG_ID,
            secrets_path=secrets_path,
            dry_run=dry_run,
        )
    )


async def _apply(
    path: str, space_name: str, token: str, org_id: str, dry_run: bool
) -> None:
    check_credentials(token)
    if not space_name:
        click.echo("metablock space is required", err=True)
        raise click.Abort()
    p = Path(path)
    blocks = []
    for file_path in p.glob("*.yaml"):
        name = file_path.name.split(".")[0]
        text = manifest(file_path, dict(space=space_name, block=name))
        if dry_run:
            click.echo(text)
        else:
            blocks.append((name, block_config(yaml.safe_load(text))))
    if not blocks:
        click.echo("nothing to do")
        raise click.Abort()
    async with Metablock(auth_key=token, org_id=org_id) as mb:
        space = await mb.spaces.get(space_name)
        space_blocks = await mb.spaces.blocks(space.id)
        click.echo(f"space {space.name} has {len(space_blocks)} blocks")
        by_name = {s.name: s for s in space_blocks}
        for name, config in blocks:
            block = by_name.get(name)
            if block:
                # update
                await mb.blocks.update(block.id, **config)
                click.echo(f"updated block {name}")
            else:
                # create
                await mb.spaces.create_block(space.id, name=name, **config)
                click.echo(f"created new block {name}")


async def _ship(
    path: str,
    env: str,
    block_id: str,
    name: str,
    token: str,
    org_id: str,
    timeout: int = METABLOCK_API_TIMEOUT,
) -> None:
    check_credentials(token)
    if not block_id:
        click.echo("metablock block-id is required", err=True)
        raise click.Abort()
    p = Path(path)
    try:
        with temp_zipfile(p) as zip_path:
            click.echo(f"Created zip file: {zip_path}")
            async with Metablock(auth_key=token, org_id=org_id) as mb:
                block = await mb.blocks.get(block_id)
                await mb.blocks.ship(
                    block.id,
                    zip_path,
                    name=name,
                    env=env,
                    timeout=timeout,
                )
                click.echo(f"shipped {zip_path} to {block.name} {env}")
    except ValueError as e:
        click.echo(str(e), err=True)
        raise click.Abort() from None


async def decrypt_secrets(path: Path) -> dict[str, str]:
    """Secrets of a file encrypted with sops, decrypted by the sops command"""
    try:
        process = await asyncio.create_subprocess_exec(
            "sops",
            "-d",
            "--output-type",
            "json",
            str(path),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
    except FileNotFoundError:
        click.echo("sops is required to read the secrets file", err=True)
        raise click.Abort() from None
    stdout, stderr = await process.communicate()
    if process.returncode:
        click.echo(stderr.decode().strip(), err=True)
        raise click.Abort()
    secrets = json.loads(stdout).get("secrets") or {}
    return {name: str(value) for name, value in secrets.items()}


async def _deploy(
    path: str,
    server: str,
    tag: str,
    name: str,
    token: str,
    org_id: str,
    secrets_path: str | None = None,
    dry_run: bool = False,
) -> None:
    check_credentials(token)
    if not server:
        click.echo("metablock server is required", err=True)
        raise click.Abort()
    if not tag:
        click.echo("metablock tag is required", err=True)
        raise click.Abort()
    file_path = Path(path)
    app_name = file_path.name.split(".")[0]
    text = manifest(file_path, dict(server=server, app=app_name, tag=tag))
    if dry_run:
        click.echo(text)
        return
    config = yaml.safe_load(text) or {}
    secrets_file = Path(secrets_path) if secrets_path else None
    secrets_hash = ""
    if secrets_file:
        if "secrets" in config:
            click.echo("secrets are in the manifest and in the secrets file", err=True)
            raise click.Abort()
        # the API never returns the value of a secret, so the hash of the
        # encrypted file is kept on the application to tell when it changed
        secrets_hash = hashlib.sha256(secrets_file.read_bytes()).hexdigest()
        config["env"] = {**(config.get("env") or {}), SECRETS_HASH: secrets_hash}
    async with Metablock(auth_key=token, org_id=org_id) as mb:
        apps = await mb.servers.apps(server)
        app = next((a for a in apps if a.name == app_name), None)
        if app is None:
            if secrets_file:
                config["secrets"] = await decrypt_secrets(secrets_file)
            app = await mb.servers.create_app(server, name=app_name, tag=tag, **config)
            click.echo(f"created app {app.name} on server {server} with tag {tag}")
            return
        # an update is a new revision of the application even when nothing
        # changed, so only what differs from the running application is sent
        current = app.model_dump(mode="json")
        changes = {k: v for k, v in config.items() if current.get(k) != v}
        if (
            secrets_file
            and (current.get("env") or {}).get(SECRETS_HASH) != secrets_hash
        ):
            secrets = await decrypt_secrets(secrets_file)
            # a secret of the application which the file no longer has is removed
            removed = {
                n: None for n in current.get("secrets") or [] if n not in secrets
            }
            changes["secrets"] = {**removed, **secrets}
        if changes:
            app = await mb.apps.update(app.id, **changes)
            click.echo(f"updated app {app.name}: {', '.join(sorted(changes))}")
        if app.tag != tag:
            deployment = await mb.apps.create_deployment(app.id, tag=tag, name=name)
            click.echo(
                f"deployed tag {tag} to app {app.name}, revision {deployment.revision}"
            )
        elif not changes:
            click.echo(f"app {app.name} already runs tag {tag}")

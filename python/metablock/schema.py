"""Data models generated from the metablock OpenAPI spec.

Do not edit this module by hand: change ./.dev/models and run `make py-models`.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any, Literal

from pydantic import (
    AnyUrl,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    SecretStr,
)


class AccountCreate(BaseModel):
    provider: str = Field(..., title="Provider")
    """
    Provider the account is held with
    """
    provider_account_id: str | None = Field("", title="Provider Account Id")
    """
    Account id given by the provider
    """
    provider_account_name: str | None = Field("", title="Provider Account Name")
    """
    Account name given by the provider
    """
    demo: bool | None = Field(False, title="Demo")
    """
    Demo account if true
    """


class AccountStatus(StrEnum):
    unspecified = "unspecified"
    unconfirmed = "unconfirmed"
    active = "active"
    inactive = "inactive"
    closed = "closed"
    waiting_list = "waiting_list"


class AccountUpdate(BaseModel):
    provider_account_id: str | None = Field(None, title="Provider Account Id")
    """
    Account id given by the provider
    """
    provider_account_name: str | None = Field(None, title="Provider Account Name")
    """
    Account name given by the provider
    """
    demo: bool | None = Field(None, title="Demo")
    """
    Demo account if true
    """
    status: AccountStatus | None = None
    """
    Account status
    """


class AclConfig(BaseModel):
    allow: list[str] = Field(..., title="Allow")
    """
    Groups allowed to call the route
    """


class AclPlugin(BaseModel):
    """
    The route allows only the users in one of the groups

    It goes with a plugin authenticating the user, `key-auth` or `jwt`.
    """

    name: Literal["acl"] = Field("acl", title="Name")
    config: AclConfig
    """
    The groups allowed
    """


class Name(RootModel[str]):
    root: str = Field(..., max_length=64, min_length=1, title="Name")
    """
    Name of the agent shown to users, unique within the organization
    """


class AiAgentUpdate(BaseModel):
    name: Name | None = Field(None, title="Name")
    """
    Name of the agent shown to users, unique within the organization
    """
    description: str | None = Field(None, title="Description")
    """
    What the agent does
    """
    enabled: bool | None = Field(None, title="Enabled")
    """
    Whether users can see the agent and start sessions with it
    """
    public: bool | None = Field(None, title="Public")
    """
    Whether every organization can use the agent, otherwise only the organization owning it
    """


class MaxTokens(RootModel[int]):
    root: int = Field(..., gt=0, title="Max Tokens")
    """
    Maximum tokens of a response
    """


class AiAgentVersion(BaseModel):
    """
    A version of an agent, never changed once saved
    """

    model_id: str = Field(..., title="Model Id")
    """
    Model the agent runs on by default
    """
    system: str = Field(..., min_length=1, title="System")
    """
    System prompt
    """
    tools: list[str] | None = Field(None, title="Tools")
    """
    Names of the tools the agent may call, empty for none
    """
    max_tokens: MaxTokens | None = Field(None, title="Max Tokens")
    """
    Maximum tokens of a response
    """
    additional_fields: dict[str, Any] | None = Field(None, title="Additional Fields")
    """
    Model specific request fields, such as the reasoning configuration
    """
    prompt_cache: bool | None = Field(False, title="Prompt Cache")
    """
    Cache the prompt, only for models supporting prompt caching
    """
    max_iterations: int | None = Field(25, gt=0, title="Max Iterations")
    """
    Maximum model calls in one turn
    """
    version: int = Field(..., title="Version")
    """
    Version number, from 1
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the version was saved
    """


class AiAgentVersionCreate(BaseModel):
    """
    What an agent runs on: its model, system prompt, tools and limits
    """

    model_id: str = Field(..., title="Model Id")
    """
    Model the agent runs on by default
    """
    system: str = Field(..., min_length=1, title="System")
    """
    System prompt
    """
    tools: list[str] | None = Field(None, title="Tools")
    """
    Names of the tools the agent may call, empty for none
    """
    max_tokens: MaxTokens | None = Field(None, title="Max Tokens")
    """
    Maximum tokens of a response
    """
    additional_fields: dict[str, Any] | None = Field(None, title="Additional Fields")
    """
    Model specific request fields, such as the reasoning configuration
    """
    prompt_cache: bool | None = Field(False, title="Prompt Cache")
    """
    Cache the prompt, only for models supporting prompt caching
    """
    max_iterations: int | None = Field(25, gt=0, title="Max Iterations")
    """
    Maximum model calls in one turn
    """


class ContextWindow(RootModel[int]):
    root: int = Field(..., gt=0, title="Context Window")
    """
    Tokens of the context window
    """


class MaxOutputTokens(RootModel[int]):
    root: int = Field(..., gt=0, title="Max Output Tokens")
    """
    Maximum tokens of a response
    """


class AiToolName(StrEnum):
    """
    A tool agents can call, by the name the websocket server registers it as

    A public tool can be added by any organization to its own agents, a
    private one only by the metablock admins.
    """

    log_query = "log_query"
    fetch_url = "fetch_url"
    run_python = "run_python"


class ApiKey(BaseModel):
    """
    Credentials of an account, an account can have several
    """

    account_id: int = Field(..., title="Account Id")
    """
    Account the key belongs to
    """
    name: str = Field(..., title="Name")
    """
    Key name, unique in the account
    """
    payload: dict[str, Any] = Field(..., title="Payload")
    """
    Credentials, as described by the api_key_schema of the provider
    """
    demo: bool = Field(..., title="Demo")
    """
    Key of a demo account if true
    """


class ApiKeyUpdate(BaseModel):
    name: str = Field(..., max_length=128, title="Name")
    """
    Key name, unique in the account
    """
    payload: dict[str, Any] = Field(..., title="Payload")
    """
    Credentials, as described by the api_key_schema of the provider
    """
    demo: bool | None = Field(False, title="Demo")
    """
    Key of a demo account if true
    """


class ApiToken(BaseModel):
    id: str = Field(..., title="Id")
    """
    Token unique ID - not the key
    """
    key: str = Field(..., title="Key")
    """
    Token key
    """
    created_at: AwareDatetime = Field(..., title="Created At")
    """
    Token creation date
    """
    access_count: int | None = Field(0, title="Access Count")
    """
    Token usage count
    """
    expires_at: AwareDatetime | None = Field(None, title="Expires At")
    """
    Token expiration date
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    List of tags associated with the token
    """
    last_access: AwareDatetime | None = Field(None, title="Last Access")
    """
    Last access timestamp
    """


class ApiTokenCreate(BaseModel):
    tags: list[str] | None = Field(None, title="Tags")
    """
    List of tags associated with the token
    """
    ttl: int | None = Field(None, title="Ttl")
    """
    Token expiration time in seconds
    """


class AppDeploymentCreate(BaseModel):
    tag: str = Field(..., title="Tag")
    """
    Tag of the image to ship
    """
    name: str | None = Field("", title="Name")
    """
    Name of the deployment - what is being shipped, or why
    """


class AppJobCreate(BaseModel):
    command: list[str] | None = Field(None, title="Command")
    """
    Command to run instead of the one of the application, for this job only
    """
    env: dict[str, str] | None = Field(None, title="Env")
    """
    Environment variables added to the ones of the application, for this job only - a variable the application sets already is replaced
    """


class AppKind(StrEnum):
    """
    What an application is: a long running service or a job application

    A ``service`` keeps the number of replicas it asks for running, and is
    reached at its endpoint. A ``job`` application keeps no replica running:
    each job started from it is one replica, which runs until it exits.

    The kinds are stored by position, so a new one is only ever appended.
    """

    unspecified = "unspecified"
    service = "service"
    job = "job"


class AppLogLine(BaseModel):
    """
    A line an application wrote to its output
    """

    time: AwareDatetime = Field(..., title="Time")
    """
    When the line was written
    """
    line: str = Field(..., title="Line")
    """
    The line, as the application wrote it
    """


class AppState(StrEnum):
    """
    Lifecycle state of an application running on a server

    An application is ``pending`` while its replicas are starting, ``running``
    once one of them is up and ``stopped`` when it asks for none. It is
    ``failed`` when it could not be shipped to the server, and
    ``status_message`` says why. A job application is ``ready`` once its
    revision is shipped and jobs can be started from it.

    Deleting an application puts it in ``deleting``; it is gone once the
    replicas are, and a removal which cannot make progress leaves it in
    ``failed_delete``.

    The states are stored by position, so a new one is only ever appended.
    """

    unspecified = "unspecified"
    pending = "pending"
    running = "running"
    stopped = "stopped"
    failed = "failed"
    deleting = "deleting"
    failed_delete = "failed_delete"
    ready = "ready"


class AppToken(BaseModel):
    token: str = Field(..., title="Token")
    """
    Token the app exchanges for a session
    """
    expires: AwareDatetime = Field(..., title="Expires")
    """
    When the token expires
    """


class Architecture(StrEnum):
    """
    CPU architecture of the machines of a server

    A server running both launches whichever machine has capacity, so the
    images of its applications are built for both
    """

    x86_64 = "x86_64"
    arm64 = "arm64"


class BlockAccess(StrEnum):
    """
    Who can reach the pages served by an html block

    ``ADMIN`` are the members of the space admin org, the org with the same
    id as the space. Append new members to keep the ordinal ``int_value`` of
    the existing ones stable.
    """

    public = "public"
    authenticated = "authenticated"
    admin = "admin"


class BlockExtension(BaseModel):
    space_extension_id: str = Field(..., title="Space Extension Id")
    """
    Space Extension ID
    """
    extension_id: str = Field(..., title="Extension Id")
    """
    Extension ID
    """
    name: str = Field(..., title="Name")
    """
    Extension name
    """
    enabled: bool = Field(..., title="Enabled")
    """
    Is the extension enabled in the block
    """
    config: dict[str, Any] | None = Field(None, title="Config")
    """
    Extension configuration of the block
    """


class BodySetAgentVersion(BaseModel):
    version: int = Field(..., gt=0, title="Version")
    """
    Version to make current
    """


class BodyUploadOrgLogo(BaseModel):
    file: str = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="File",
    )
    """
    The image to use as logo
    """


class Certificate(BaseModel):
    serial_number: str = Field(..., title="Serial Number")
    """
    Serial number of the certificate
    """
    version: str = Field(..., title="Version")
    issued_on: AwareDatetime = Field(..., title="Issued On")
    expires_on: AwareDatetime = Field(..., title="Expires On")
    issuer: dict[str, Any] = Field(..., title="Issuer")
    created: AwareDatetime = Field(..., title="Created")
    """
    created
    """
    cert: str = Field(..., title="Cert")
    """
    public certificate
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    An optional set of strings
    """


class Country(BaseModel):
    alpha_2: str = Field(..., max_length=2, min_length=2, title="Alpha 2")
    """
    Country alpha 2 letter code
    """
    alpha_3: str = Field(..., max_length=3, min_length=3, title="Alpha 3")
    """
    Country alpha 3 letter code
    """
    numeric: str = Field(..., max_length=3, min_length=3, title="Numeric")
    """
    Country numeric code
    """
    name: str = Field(..., title="Name")
    """
    Country name
    """
    official_name: str = Field(..., title="Official Name")
    """
    Country official name
    """


class CreateExtension(BaseModel):
    name: str = Field(..., title="Name")
    """
    Extension name
    """
    schema_: dict[str, Any] = Field(..., alias="schema", title="Schema")
    """
    Extension JSON schema
    """
    webhook_active: bool | None = Field(False, title="Webhook Active")
    """
    Is the webhook active
    """
    webhook_url: str | None = Field("", title="Webhook Url")
    """
    Webhook URL
    """


class CreateOrg(BaseModel):
    email: str = Field(..., title="Email")
    """
    Email address of the organization
    """
    short_name: str = Field(..., title="Short Name")
    """
    Org unique short name - must be a slug
    """
    full_name: str | None = Field("", title="Full Name")
    """
    Full name of the organization
    """
    registered_name: str | None = Field("", title="Registered Name")
    """
    Registered name of the organization
    """
    registration_number: str | None = Field("", title="Registration Number")
    """
    Registration number of the organization
    """
    status: AccountStatus | None = AccountStatus.active
    country: str | None = Field("", title="Country")
    """
    Country of the organization as an ISO 3166-1 alpha-2 code
    """
    address: str | None = Field("", title="Address")
    """
    Address of the organization
    """
    website: str | None = Field("", title="Website")
    """
    Website of the organization
    """


class CreateOrgApp(BaseModel):
    name: str = Field(..., max_length=32, title="Name")
    """
    Name of the app - must be a slug
    """
    role: str | None = Field("member", title="Role")
    """
    Id or name of the role granted to the app, which is what makes it a member. It must be a role of the organization creating the app.
    """


class CreateOrgInvite(BaseModel):
    email: str = Field(..., title="Email")
    """
    Email address to invite
    """
    role: str | None = Field("member", title="Role")
    """
    Id or name of the role the invitee is granted when accepting, which is what makes them a member. It must be a role of the organization sending the invite. Further roles can be granted once they have joined.
    """
    message: str | None = Field("", max_length=1000, title="Message")
    """
    Optional note from the inviter, included in the email
    """


class CreateSpaceExtension(BaseModel):
    name: str = Field(..., title="Name")
    """
    Extension name
    """
    config: dict[str, Any] = Field(..., title="Config")
    """
    Extension configuration
    """


class Dashboard(BaseModel):
    id: int = Field(..., title="Id")
    """
    Dashboard id
    """
    name: str = Field(..., title="Name")
    """
    Dashboard name
    """
    config: dict[str, Any] = Field(..., title="Config")
    """
    Dashboard json data
    """
    last_modified: AwareDatetime | None = Field(None, title="Last Modified")
    """
    Dashboard last modified
    """
    default: bool | None = Field(False, title="Default")
    """
    Default dashboard
    """
    user_id: str | None = Field("", title="User Id")
    """
    User ID
    """


class DashboardCreate(BaseModel):
    """
    Update an existing dashboard
    """

    name: str = Field(..., title="Name")
    """
    Dashboard name
    """
    config: dict[str, Any] = Field(..., title="Config")
    """
    Dashboard json data
    """
    default: bool | None = Field(False, title="Default")
    """
    Default dashboard
    """


class DashboardUpdate(BaseModel):
    """
    Update an existing dashboard
    """

    name: str | None = Field(None, title="Name")
    """
    Dashboard name
    """
    config: dict[str, Any] | None = Field(None, title="Config")
    """
    Dashboard json data
    """
    default: bool | None = Field(None, title="Default")
    """
    Default dashboard
    """


class DeploymentState(StrEnum):
    """
    Outcome of shipping a tag of an application to a server

    A deployment is ``pending`` while the replicas of the new tag are taking
    over from the ones before them. It ``succeeded`` once they are all
    running, and ``failed`` when they could not be, with
    ``status_message`` saying why - the tag running before it is left in
    place, so a deployment which fails does not take the application down.

    The states are stored by position, so a new one is only ever appended.
    """

    unspecified = "unspecified"
    pending = "pending"
    succeeded = "succeeded"
    failed = "failed"


class DnsRecordType(StrEnum):
    """
    Type of a DNS record in the zone of a hosted space
    """

    unspecified = "unspecified"
    a = "a"
    aaaa = "aaaa"
    caa = "caa"
    cname = "cname"
    ds = "ds"
    https = "https"
    mx = "mx"
    naptr = "naptr"
    ns = "ns"
    ptr = "ptr"
    soa = "soa"
    spf = "spf"
    srv = "srv"
    sshfp = "sshfp"
    svcb = "svcb"
    tlsa = "tlsa"
    txt = "txt"


class DomainStatus(StrEnum):
    """
    Whether the organization of a space proved it controls the domain
    """

    pending = "pending"
    verified = "verified"


class Env(StrEnum):
    unspecified = "unspecified"
    dev = "dev"
    stage = "stage"
    prod = "prod"


class Extension(BaseModel):
    id: str = Field(..., title="Id")
    """
    Extension ID
    """
    name: str = Field(..., title="Name")
    """
    Extension name
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization ID
    """
    org_name: str = Field(..., title="Org Name")
    """
    Extension Organization name
    """
    schema_: dict[str, Any] = Field(..., alias="schema", title="Schema")
    """
    Extension JSON schema
    """
    block_schema: dict[str, Any] | None = Field(None, title="Block Schema")
    """
    JSON schema of the extension configuration of a block
    """
    webhook_active: bool | None = Field(False, title="Webhook Active")
    """
    Is the webhook active
    """
    webhook_url: str | None = Field("", title="Webhook Url")
    """
    Webhook URL
    """
    docs: str | None = Field("", title="Docs")
    """
    Extension documentation
    """
    public: bool | None = Field(False, title="Public")
    """
    Whether the extension is public, listed for every organization, rather than kept to the organization that published it
    """


class FileSystemMount(BaseModel):
    name: str = Field(..., title="Name")
    """
    Name of the file system to mount
    """
    path: str = Field(..., title="Path")
    """
    Absolute path inside the application the file system is at
    """


class FileSystemState(StrEnum):
    """
    Lifecycle state of a file system

    A file system is ``attaching`` while it is being made reachable from the
    server it is attached to, and ``detaching`` while it is being removed
    from the one it leaves - moving it to another server goes through both.
    Deleting it puts it in ``terminating`` until its storage is gone.

    The states are stored by position, so a new one is only ever appended.
    """

    unspecified = "unspecified"
    pending = "pending"
    detached = "detached"
    attaching = "attaching"
    attached = "attached"
    detaching = "detaching"
    terminating = "terminating"
    failed = "failed"


class FileSystemUpdate(BaseModel):
    server: str | None = Field(None, title="Server")
    """
    ID or name of the server the file system is attached to, in the same zone. Attaching it to another server moves it there, and null detaches it
    """


class HttpMethod(StrEnum):
    get = "get"
    post = "post"
    put = "put"
    delete = "delete"
    patch = "patch"
    head = "head"


class IdentityProvider(StrEnum):
    """
    The issuer of the tokens an app exchanges for a session
    """

    aws = "aws"
    eks = "eks"
    github = "github"
    metablock = "metablock"


class IdentityToken(BaseModel):
    token: str = Field(..., min_length=1, title="Token")
    """
    Token an identity provider issued to the workload, for the audience of the API
    """


class InstanceMetricsPoint(BaseModel):
    time: AwareDatetime = Field(..., title="Time")
    """
    When the CPU and memory were measured
    """
    cpu_percent: float | None = Field(None, title="Cpu Percent")
    """
    Percentage of the CPU in use, 100 when every vCPU is busy, empty when not known yet for an instance which just started
    """
    memory_used_bytes: int = Field(..., title="Memory Used Bytes")
    """
    Memory in use
    """
    memory_total_bytes: int = Field(..., title="Memory Total Bytes")
    """
    Memory of the instance
    """


class InstanceType(StrEnum):
    """
    Size and shape of the machines running in a server

    The `general` family is balanced, `compute` gives more processing power
    per unit of memory and `memory` more memory per unit of processing power.

    | instance type | vCPU | memory |
    |---|---|---|
    | `general-small` | 2 | 8 GB |
    | `general-medium` | 4 | 16 GB |
    | `general-large` | 8 | 32 GB |
    | `compute-small` | 2 | 4 GB |
    | `compute-medium` | 4 | 8 GB |
    | `compute-large` | 8 | 16 GB |
    | `memory-medium` | 4 | 32 GB |
    | `memory-large` | 8 | 64 GB |
    """

    general_small = "general-small"
    general_medium = "general-medium"
    general_large = "general-large"
    compute_small = "compute-small"
    compute_medium = "compute-medium"
    compute_large = "compute-large"
    memory_medium = "memory-medium"
    memory_large = "memory-large"


class InstanceTypeSpec(BaseModel):
    name: InstanceType
    """
    Instance type
    """
    vcpu: int = Field(..., title="Vcpu")
    """
    Number of virtual CPUs of each machine
    """
    memory_gb: int = Field(..., title="Memory Gb")
    """
    Memory of each machine in GB
    """


class InviteStatus(StrEnum):
    """
    Lifecycle of an invitation.

    ``expired`` is stored rather than derived so a listing can be filtered by
    status in one query; a pending invite past its expiry is reported, and
    written back, as expired when it is read.
    """

    pending = "pending"
    accepted = "accepted"
    revoked = "revoked"
    expired = "expired"


class JobState(StrEnum):
    """
    Lifecycle state of a job started from a job application

    A job is ``pending`` while its replica is being placed and started, and
    ``running`` once it is up. It has ``succeeded`` when the replica exits with
    code 0, and ``failed`` when it exits with any other code or could not be
    started, with ``status_message`` saying why. A job stopped by its caller
    is ``stopped``.

    The states are stored by position, so a new one is only ever appended.
    """

    unspecified = "unspecified"
    pending = "pending"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
    stopped = "stopped"


class JwtConfig(BaseModel):
    cookie_names: list[str] = Field(..., title="Cookie Names")
    """
    Cookies the session token is read from
    """


class JwtPlugin(BaseModel):
    """
    The route asks for the session token of a user, read from a cookie

    A route with `key-auth` too takes the API key or the session token, either
    one.
    """

    name: Literal["jwt"] = Field("jwt", title="Name")
    config: JwtConfig
    """
    Where the session token is read from
    """


class KeyAuthConfig(BaseModel):
    key_names: list[str] = Field(..., title="Key Names")
    """
    Headers the API key is read from, the first one present wins
    """
    hide_credentials: bool | None = Field(False, title="Hide Credentials")
    """
    Remove the API key from the request sent to the upstream
    """


class KeyAuthPlugin(BaseModel):
    """
    The route asks for the API key of a user

    A route with `jwt` too takes the API key or the session token, either one.
    """

    name: Literal["key-auth"] = Field("key-auth", title="Name")
    config: KeyAuthConfig
    """
    Where the API key is read from
    """


class LoginApproval(BaseModel):
    """
    A command line login the user approves
    """

    code_challenge: str = Field(
        ..., pattern="^[A-Za-z0-9_-]{43}$", title="Code Challenge"
    )
    """
    SHA-256 hash of the code verifier, encoded in base64url without padding
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    List of tags given to the token the login creates
    """


class LoginCode(BaseModel):
    code: str = Field(..., title="Code")
    """
    Code to exchange for an API token, valid once
    """


class LoginCodeExchange(BaseModel):
    code: str = Field(..., title="Code")
    """
    Code to exchange for an API token, valid once
    """
    code_verifier: str = Field(
        ..., pattern="^[A-Za-z0-9._~-]{43,128}$", title="Code Verifier"
    )
    """
    Random secret whose hash was sent when the login was approved
    """


class MetablockPermission(StrEnum):
    full_permission = "full_permission"
    org_update = "org_update"
    org_logo_update = "org_logo_update"
    org_members_read = "org_members_read"
    org_invites_read = "org_invites_read"
    org_invites_create = "org_invites_create"
    org_invites_delete = "org_invites_delete"
    org_roles_create = "org_roles_create"
    org_roles_read = "org_roles_read"
    org_roles_update = "org_roles_update"
    org_roles_delete = "org_roles_delete"
    org_apps_read = "org_apps_read"
    org_apps_create = "org_apps_create"
    org_apps_delete = "org_apps_delete"
    org_app_identities_read = "org_app_identities_read"
    org_app_identities_create = "org_app_identities_create"
    org_app_identities_delete = "org_app_identities_delete"
    org_app_token_create = "org_app_token_create"
    space_create = "space_create"
    space_read = "space_read"
    space_update = "space_update"
    space_delete = "space_delete"
    blocks_create = "blocks_create"
    blocks_read = "blocks_read"
    blocks_update = "blocks_update"
    blocks_delete = "blocks_delete"
    blocks_certificate_read = "blocks_certificate_read"
    deployments_create = "deployments_create"
    deployments_read = "deployments_read"
    servers_create = "servers_create"
    servers_read = "servers_read"
    servers_update = "servers_update"
    servers_delete = "servers_delete"
    server_apps_create = "server_apps_create"
    server_apps_read = "server_apps_read"
    server_apps_update = "server_apps_update"
    server_app_deployments_create = "server_app_deployments_create"


class CacheRead(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Cache Read"
    )
    """
    Price of a million input tokens read from cache, none when the model has no prompt caching
    """


class CacheWrite(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Cache Write"
    )
    """
    Price of a million input tokens written to cache for 5 minutes, none when the model has no prompt caching
    """


class CacheWrite1h(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Cache Write 1H"
    )
    """
    Price of a million input tokens written to cache for 1 hour
    """


class LongContextTokens(RootModel[int]):
    root: int = Field(..., gt=0, title="Long Context Tokens")
    """
    Input tokens of a request above which the long context prices apply, none when the model has no long context prices
    """


class LongContextInput(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Long Context Input"
    )
    """
    Price of a million input tokens in a long context request
    """


class LongContextOutput(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Long Context Output"
    )
    """
    Price of a million output tokens in a long context request
    """


class LongContextCacheRead(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ...,
        pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$",
        title="Long Context Cache Read",
    )
    """
    Price of a million cache read tokens in a long context request
    """


class LongContextCacheWrite(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ...,
        pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$",
        title="Long Context Cache Write",
    )
    """
    Price of a million 5 minute cache write tokens in a long context request
    """


class LongContextCacheWrite1h(RootModel[str]):
    model_config = ConfigDict(
        regex_engine="python-re",
    )
    root: str = Field(
        ...,
        pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$",
        title="Long Context Cache Write 1H",
    )
    """
    Price of a million 1 hour cache write tokens in a long context request
    """


class ModelPrices(BaseModel):
    """
    A version of the prices of a model
    """

    model_config = ConfigDict(
        regex_engine="python-re",
    )
    currency: str | None = Field("USD", max_length=3, min_length=3, title="Currency")
    """
    ISO 4217 code of the currency of the prices
    """
    input: str = Field(..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Input")
    """
    Price of a million input tokens
    """
    output: str = Field(
        ..., pattern="^(?!^[-+.]*$)[+-]?0*\\d*\\.?\\d*$", title="Output"
    )
    """
    Price of a million output tokens
    """
    cache_read: CacheRead | None = Field(None, title="Cache Read")
    """
    Price of a million input tokens read from cache, none when the model has no prompt caching
    """
    cache_write: CacheWrite | None = Field(None, title="Cache Write")
    """
    Price of a million input tokens written to cache for 5 minutes, none when the model has no prompt caching
    """
    cache_write_1h: CacheWrite1h | None = Field(None, title="Cache Write 1H")
    """
    Price of a million input tokens written to cache for 1 hour
    """
    long_context_tokens: LongContextTokens | None = Field(
        None, title="Long Context Tokens"
    )
    """
    Input tokens of a request above which the long context prices apply, none when the model has no long context prices
    """
    long_context_input: LongContextInput | None = Field(
        None, title="Long Context Input"
    )
    """
    Price of a million input tokens in a long context request
    """
    long_context_output: LongContextOutput | None = Field(
        None, title="Long Context Output"
    )
    """
    Price of a million output tokens in a long context request
    """
    long_context_cache_read: LongContextCacheRead | None = Field(
        None, title="Long Context Cache Read"
    )
    """
    Price of a million cache read tokens in a long context request
    """
    long_context_cache_write: LongContextCacheWrite | None = Field(
        None, title="Long Context Cache Write"
    )
    """
    Price of a million 5 minute cache write tokens in a long context request
    """
    long_context_cache_write_1h: LongContextCacheWrite1h | None = Field(
        None, title="Long Context Cache Write 1H"
    )
    """
    Price of a million 1 hour cache write tokens in a long context request
    """
    version: int = Field(..., title="Version")
    """
    Version of the prices, from 1
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the prices took effect
    """


class ModelSpeed(StrEnum):
    """
    How fast a model answers, compared to other models
    """

    unspecified = "unspecified"
    fast = "fast"
    balanced = "balanced"
    slow = "slow"


class Org(BaseModel):
    email: str = Field(..., title="Email")
    """
    Email address of the organization
    """
    short_name: str = Field(..., title="Short Name")
    """
    Org unique short name - must be a slug
    """
    full_name: str | None = Field("", title="Full Name")
    """
    Full name of the organization
    """
    registered_name: str | None = Field("", title="Registered Name")
    """
    Registered name of the organization
    """
    registration_number: str | None = Field("", title="Registration Number")
    """
    Registration number of the organization
    """
    status: AccountStatus | None = AccountStatus.active
    country: str | None = Field("", title="Country")
    """
    Country of the organization as an ISO 3166-1 alpha-2 code
    """
    address: str | None = Field("", title="Address")
    """
    Address of the organization
    """
    website: str | None = Field("", title="Website")
    """
    Website of the organization
    """
    id: str = Field(..., title="Id")
    created: AwareDatetime = Field(..., title="Created")
    additional_info: dict[str, Any] | None = Field(None, title="Additional Info")
    logo_id: int | None = Field(None, title="Logo Id")
    """
    Id of the asset holding the organization logo
    """
    login_days: int | None = Field(14, ge=1, le=14, title="Login Days")
    """
    Days a command line login of a member lasts. The shortest among the organizations of the member applies
    """


class OrgApp(BaseModel):
    app_id: str = Field(..., title="App Id")
    """
    App unique ID
    """
    org_id: str = Field(..., title="Org Id")
    """
    ID of the organization managing the app
    """
    name: str = Field(..., title="Name")
    """
    Name of the app
    """
    status: AccountStatus
    """
    Status of the app account
    """
    roles: list[str] | None = Field(None, title="Roles")
    """
    Roles of the organization the app holds
    """


class OrgInvite(BaseModel):
    id: str = Field(..., title="Id")
    """
    Invite unique ID
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization ID
    """
    org_name: str | None = Field("", title="Org Name")
    """
    Organization short name
    """
    org_full_name: str | None = Field("", title="Org Full Name")
    """
    Organization full name
    """
    email: str = Field(..., title="Email")
    """
    Email address invited
    """
    role_id: str = Field(..., title="Role Id")
    """
    Id of the role granted on acceptance
    """
    role: str | None = Field("", title="Role")
    """
    Name of the role granted when the invite is accepted
    """
    status: InviteStatus
    """
    Status of the invitation
    """
    message: str | None = Field("", title="Message")
    """
    Note from the inviter
    """
    invited_by_email: str | None = Field("", title="Invited By Email")
    """
    Email of the user who sent the invite
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the invite was created
    """
    expires: AwareDatetime = Field(..., title="Expires")
    """
    When the invite stops being valid
    """
    accepted: AwareDatetime | None = Field(None, title="Accepted")
    """
    When the invite was accepted
    """


class OrgMember(BaseModel):
    user_id: str = Field(..., title="User Id")
    """
    User ID
    """
    email: str = Field(..., title="Email")
    """
    User email
    """
    first_name: str | None = Field("", title="First Name")
    """
    User first name
    """
    last_name: str | None = Field("", title="Last Name")
    """
    User last name
    """
    space_id: str | None = Field("", title="Space Id")
    """
    Space ID
    """
    status: AccountStatus | None = AccountStatus.unspecified
    """
    Status of the user account
    """
    org_id: str | None = Field("", title="Org Id")
    """
    Organization ID
    """
    org_name: str | None = Field("", title="Org Name")
    """
    Organization short name
    """
    org_full_name: str | None = Field("", title="Org Full Name")
    """
    Organization full name
    """
    org_email: str | None = Field("", title="Org Email")
    """
    Organization email address
    """
    org_logo_id: int | None = Field(None, title="Org Logo Id")
    """
    Id of the asset holding the organization logo
    """
    roles: list[str] | None = Field(None, title="Roles")
    """
    List of roles
    """


class OrgRoleNamedPermissionsMetablockPermission(BaseModel):
    description: str | None = Field("", max_length=256, title="Description")
    """
    Role description
    """
    permissions: list[MetablockPermission] | None = Field(None, title="Permissions")
    """
    List of permissions for this role
    """
    name: str = Field(..., max_length=32, title="Name")
    """
    Role name - must be a slug, unique within the organization
    """
    id: str = Field(..., title="Id")
    """
    Role unique ID
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization ID
    """
    members: int | None = Field(0, title="Members")
    """
    Number of organization members with this role
    """


class PeeringCreate(BaseModel):
    server1: str = Field(..., title="Server1")
    """
    First server ID or name
    """
    server2: str = Field(..., title="Server2")
    """
    Second server ID or name
    """


class PeeringState(StrEnum):
    """
    Lifecycle state of a connection between two servers
    """

    unspecified = "unspecified"
    pending = "pending"
    active = "active"
    failed = "failed"
    deleted = "deleted"


class PhotoProvider(StrEnum):
    unsplash = "unsplash"
    pixabay = "pixabay"


class ProviderKind(StrEnum):
    unspecified = "unspecified"
    exchange = "exchange"
    broker = "broker"
    data = "data"
    ai = "ai"


class PublicAiAgent(BaseModel):
    """
    An agent users can start sessions with
    """

    id: str = Field(..., title="Id")
    """
    Agent unique ID
    """
    name: str = Field(..., title="Name")
    """
    Name of the agent shown to users
    """
    description: str = Field(..., title="Description")
    """
    What the agent does
    """


class PublicAiTool(BaseModel):
    """
    A tool organizations can add to their agents
    """

    name: AiToolName
    """
    Name of the tool, as agents list it
    """
    description: str = Field(..., title="Description")
    """
    What the tool does
    """


class RedirectConfig(BaseModel):
    location: str = Field(..., title="Location")
    """
    URL the requests are redirected to
    """
    status_code: int | None = Field(301, title="Status Code")
    """
    HTTP status of the redirect
    """
    keep_incoming_path: bool | None = Field(False, title="Keep Incoming Path")
    """
    Append the path and the query of the request to the URL
    """


class RedirectPlugin(BaseModel):
    """
    The route redirects every request to another URL
    """

    name: Literal["redirect"] = Field("redirect", title="Name")
    config: RedirectConfig
    """
    Where the requests go
    """


class RegistryAuth(BaseModel):
    """
    Credentials for a registry which does not serve the image publicly

    They are held for the application to be pulled with and never read back
    """

    username: str = Field(..., title="Username")
    """
    Registry username
    """
    password: SecretStr = Field(..., title="Password")
    """
    Registry password or access token
    """


class RoleNamedPermissionsMetablockPermission(BaseModel):
    description: str | None = Field("", max_length=256, title="Description")
    """
    Role description
    """
    permissions: list[MetablockPermission] | None = Field(None, title="Permissions")
    """
    List of permissions for this role
    """
    name: str = Field(..., max_length=32, title="Name")
    """
    Role name - must be a slug, unique within the organization
    """


class ServerApp(BaseModel):
    image: str | None = Field("", title="Image")
    """
    Repository the image of the application is pulled from, without a tag - which tag of it runs is decided by a deployment
    """
    command: list[str] | None = Field(None, title="Command")
    """
    Command to run - the command of the image when empty
    """
    env: dict[str, str] | None = Field(None, title="Env")
    """
    Environment variables passed to every replica
    """
    network_admin: bool | None = Field(False, title="Network Admin")
    """
    Whether the application may create tunnel devices and forward traffic for other machines, which a VPN or a router needs and an ordinary application does not. It is granted the network privileges to do so on the machine running it, so ask for it only where it is needed. Takes effect on the next deployment
    """
    cpu: float | None = Field(0, ge=0.0, title="Cpu")
    """
    vCPUs reserved for each replica of the application
    """
    memory: int | None = Field(0, ge=0, title="Memory")
    """
    Memory reserved for each replica of the application, in MiB
    """
    port: int | None = Field(0, ge=0, le=65535, title="Port")
    """
    Port the application listens on - it is reachable at its endpoint on this port, and an application nothing connects to leaves it unset
    """
    size: int | None = Field(1, ge=0, title="Size")
    """
    Desired number of replicas of the application - a replica runs on any machine of the server with room for what it asks for
    """
    volumes: list[str] | None = Field(None, title="Volumes")
    """
    Absolute paths inside the application which keep what is written to them. A path not listed here is part of the replica and is gone with it, so an application which has state to keep asks for the directory holding it. What is kept lives on the machine running the replica: it is there across deployments and restarts, and it is gone with the machine, so it suits an identity or a cache an application can rebuild rather than data which cannot be lost. An application asking for one runs as a single replica
    """
    file_systems: list[FileSystemMount] | None = Field(None, title="File Systems")
    """
    File systems mounted inside the application. What is written to them outlives the replicas, the machines and the server itself, and every replica sees the same files. Only a file system attached to the server of the application can be mounted, and one which is mounted cannot be detached
    """
    id: str = Field(..., title="Id")
    """
    Application unique ID
    """
    server_id: str = Field(..., title="Server Id")
    """
    Server the application runs on
    """
    server_name: str = Field(..., title="Server Name")
    """
    Name of the server
    """
    name: str = Field(..., title="Name")
    """
    Application name - unique within the server
    """
    kind: AppKind | None = AppKind.service
    """
    What the application is, a service or a job
    """
    tag: str | None = Field("", title="Tag")
    """
    Tag of the image currently running, shipped by a deployment
    """
    endpoint: str | None = Field("", title="Endpoint")
    """
    Private name the application answers on, reachable from its own server and from every server peered with it, and from nowhere else - empty until the application is shipped, or when it listens on no port. Point the upstream of a Block at it to serve the application on a domain
    """
    internet_access: bool | None = Field(True, title="Internet Access")
    """
    Whether the application can reach the internet. Chosen when the application is created and fixed for its lifetime, so an application which needs it later is created again. An application without it is still reachable from its own Server and from every Server peered with it, and can still be served on a domain by a Block
    """
    secrets: list[str] | None = Field(None, title="Secrets")
    """
    Names of the secrets passed to every replica as environment variables - their values are never read back
    """
    revision: int | None = Field(0, title="Revision")
    """
    Revision of the application currently shipped - it goes up every time what the application asks for changes
    """
    state: AppState | None = AppState.unspecified
    """
    Application state
    """
    status_message: str | None = Field("", title="Status Message")
    """
    Why the application is in its current state - empty unless something went wrong, such as the image failing to be pulled
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    Application creation timestamp
    """


class ServerAppCreate(BaseModel):
    image: str | None = Field("", title="Image")
    """
    Repository the image of the application is pulled from, without a tag - which tag of it runs is decided by a deployment
    """
    command: list[str] | None = Field(None, title="Command")
    """
    Command to run - the command of the image when empty
    """
    env: dict[str, str] | None = Field(None, title="Env")
    """
    Environment variables passed to every replica
    """
    network_admin: bool | None = Field(False, title="Network Admin")
    """
    Whether the application may create tunnel devices and forward traffic for other machines, which a VPN or a router needs and an ordinary application does not. It is granted the network privileges to do so on the machine running it, so ask for it only where it is needed. Takes effect on the next deployment
    """
    cpu: float | None = Field(0, ge=0.0, title="Cpu")
    """
    vCPUs reserved for each replica of the application
    """
    memory: int | None = Field(0, ge=0, title="Memory")
    """
    Memory reserved for each replica of the application, in MiB
    """
    port: int | None = Field(0, ge=0, le=65535, title="Port")
    """
    Port the application listens on - it is reachable at its endpoint on this port, and an application nothing connects to leaves it unset
    """
    size: int | None = Field(1, ge=0, title="Size")
    """
    Desired number of replicas of the application - a replica runs on any machine of the server with room for what it asks for
    """
    volumes: list[str] | None = Field(None, title="Volumes")
    """
    Absolute paths inside the application which keep what is written to them. A path not listed here is part of the replica and is gone with it, so an application which has state to keep asks for the directory holding it. What is kept lives on the machine running the replica: it is there across deployments and restarts, and it is gone with the machine, so it suits an identity or a cache an application can rebuild rather than data which cannot be lost. An application asking for one runs as a single replica
    """
    file_systems: list[FileSystemMount] | None = Field(None, title="File Systems")
    """
    File systems mounted inside the application. What is written to them outlives the replicas, the machines and the server itself, and every replica sees the same files. Only a file system attached to the server of the application can be mounted, and one which is mounted cannot be detached
    """
    registry_auth: RegistryAuth | None = None
    """
    Credentials to pull the image with - needed only when the registry does not serve it publicly, and never read back
    """
    secrets: dict[str, SecretStr | None] | None = Field(None, title="Secrets")
    """
    Secrets passed to every replica as environment variables, by name. A value sets the secret and null removes it, and a secret left out is kept. Values are never read back: the application lists the names of its secrets only
    """
    name: str = Field(..., title="Name")
    """
    Application name - must be a slug, unique within the server
    """
    kind: AppKind | None = AppKind.service
    """
    What the application is, chosen when it is created and fixed for its lifetime. A service keeps its replicas running. A job application keeps none: each job started from it is one replica which runs until it exits, so a job application has no size, port or volumes
    """
    internet_access: bool | None = Field(True, title="Internet Access")
    """
    Whether the application can reach the internet. Chosen when the application is created and fixed for its lifetime, so an application which needs it later is created again. An application without it is still reachable from its own Server and from every Server peered with it, and can still be served on a domain by a Block
    """
    tag: str | None = Field("", title="Tag")
    """
    Tag of the image to ship - creating an application deploys it, and every tag after this one is shipped by a deployment
    """


class ServerAppUpdate(BaseModel):
    image: str | None = Field("", title="Image")
    """
    Repository the image of the application is pulled from, without a tag - which tag of it runs is decided by a deployment
    """
    command: list[str] | None = Field(None, title="Command")
    """
    Command to run - the command of the image when empty
    """
    env: dict[str, str] | None = Field(None, title="Env")
    """
    Environment variables passed to every replica
    """
    network_admin: bool | None = Field(False, title="Network Admin")
    """
    Whether the application may create tunnel devices and forward traffic for other machines, which a VPN or a router needs and an ordinary application does not. It is granted the network privileges to do so on the machine running it, so ask for it only where it is needed. Takes effect on the next deployment
    """
    cpu: float | None = Field(0, ge=0.0, title="Cpu")
    """
    vCPUs reserved for each replica of the application
    """
    memory: int | None = Field(0, ge=0, title="Memory")
    """
    Memory reserved for each replica of the application, in MiB
    """
    port: int | None = Field(0, ge=0, le=65535, title="Port")
    """
    Port the application listens on - it is reachable at its endpoint on this port, and an application nothing connects to leaves it unset
    """
    size: int | None = Field(1, ge=0, title="Size")
    """
    Desired number of replicas of the application - a replica runs on any machine of the server with room for what it asks for
    """
    volumes: list[str] | None = Field(None, title="Volumes")
    """
    Absolute paths inside the application which keep what is written to them. A path not listed here is part of the replica and is gone with it, so an application which has state to keep asks for the directory holding it. What is kept lives on the machine running the replica: it is there across deployments and restarts, and it is gone with the machine, so it suits an identity or a cache an application can rebuild rather than data which cannot be lost. An application asking for one runs as a single replica
    """
    file_systems: list[FileSystemMount] | None = Field(None, title="File Systems")
    """
    File systems mounted inside the application. What is written to them outlives the replicas, the machines and the server itself, and every replica sees the same files. Only a file system attached to the server of the application can be mounted, and one which is mounted cannot be detached
    """
    registry_auth: RegistryAuth | None = None
    """
    Credentials to pull the image with - needed only when the registry does not serve it publicly, and never read back
    """
    secrets: dict[str, SecretStr | None] | None = Field(None, title="Secrets")
    """
    Secrets passed to every replica as environment variables, by name. A value sets the secret and null removes it, and a secret left out is kept. Values are never read back: the application lists the names of its secrets only
    """


class ServerFileSystem(BaseModel):
    id: str = Field(..., title="Id")
    """
    File system unique ID
    """
    name: str = Field(..., title="Name")
    """
    File system name
    """
    state: FileSystemState | None = FileSystemState.unspecified
    """
    File system state
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    File system creation timestamp
    """


class ServerState(StrEnum):
    """
    Lifecycle state of a server or one of its instances

    A server is ``failed`` when its resources could not be created, or when
    its auto scaling group fails to launch a machine, and ``status_message``
    says why.

    Deleting a server puts it in ``terminating``: its resources are removed
    over as many passes as it takes, and the server is gone once they are.
    A teardown which cannot make progress leaves it in ``failed_terminate``
    with the resources it could not remove in ``status_message``.

    The states are stored by position, so a new one is only ever appended.
    """

    unspecified = "unspecified"
    pending = "pending"
    running = "running"
    stopping = "stopping"
    stopped = "stopped"
    terminated = "terminated"
    failed = "failed"
    terminating = "terminating"
    failed_terminate = "failed_terminate"


class ServerUpdate(BaseModel):
    instance_type: InstanceType | None = None
    """
    Instance type of the server machines
    """
    spot: bool | None = Field(False, title="Spot")
    """
    Use interruptible instances rather than dedicated ones
    """
    architectures: list[Architecture] | None = Field(
        None, min_length=1, title="Architectures"
    )
    """
    CPU architectures of the machines of the server. A server with more than one launches whichever machine has capacity, so the images of its applications must be built for each of them. Takes effect when the machines are next replaced
    """
    size_min: int | None = Field(1, ge=0, title="Size Min")
    """
    Number of instances the server always runs. A server with a minimum of 0 runs no instance while none of its applications is running
    """
    size_max: int | None = Field(1, ge=1, title="Size Max")
    """
    Largest number of instances of the server. The server adds an instance, up to this number, when an application does not fit on the running ones, and removes the instances left empty
    """
    suspended: bool | None = Field(False, title="Suspended")
    """
    Stop the machines of the server without releasing it - the network, the address range and the connections to other servers are kept, and the server runs its instances again when resumed
    """


class Session(BaseModel):
    user_agent: str | None = Field("", title="User Agent")
    """
    User agent of the browser
    """
    ip: str | None = Field("", title="Ip")
    """
    IP address the session was opened from
    """
    id: str = Field(..., title="Id")
    """
    Session unique ID
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the session was opened
    """
    expires: AwareDatetime = Field(..., title="Expires")
    """
    When the session expires
    """
    last_access: AwareDatetime | None = Field(None, title="Last Access")
    """
    When the session was last used
    """
    last_ip: str | None = Field("", title="Last Ip")
    """
    IP address the session was last used from
    """
    current: bool | None = Field(False, title="Current")
    """
    The session of the request listing the sessions
    """


class Space(BaseModel):
    cdn: str | None = Field("", title="Cdn")
    """
    CDN domain
    """
    cdn_id: str | None = Field("", title="Cdn Id")
    """
    CDN ID
    """
    hosted: bool | None = Field(False, title="Hosted")
    """
    Does metablock run DNS for the domain of the space? When false the space provides its own DNS records.
    """
    name: str = Field(..., title="Name")
    """
    Space unique name - must be a slug
    """
    domain: str = Field(..., title="Domain")
    """
    Domain name
    """
    id: str = Field(..., title="Id")
    """
    Space unique ID
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization ID
    """
    org_name: str = Field(..., title="Org Name")
    """
    Organization name
    """
    domain_status: DomainStatus | None = DomainStatus.pending
    """
    Has the organization proved it controls the domain? A space whose domain is pending cannot have blocks or DNS records
    """


class SpaceBlockExtension(BaseModel):
    block_id: str = Field(..., title="Block Id")
    """
    Block ID
    """
    name: str = Field(..., title="Name")
    """
    Block name
    """
    full_name: str = Field(..., title="Full Name")
    """
    Full name of the block
    """
    html: bool = Field(..., title="Html")
    """
    Is the block an HTML block?
    """
    url: str = Field(..., title="Url")
    """
    The URL for the block
    """
    enabled: bool = Field(..., title="Enabled")
    """
    Is the extension enabled in the block
    """
    supported: bool = Field(..., title="Supported")
    """
    Can the extension be enabled in the block
    """
    config: dict[str, Any] | None = Field(None, title="Config")
    """
    Extension configuration of the block, empty when disabled
    """


class SpaceCreate(BaseModel):
    cdn: str | None = Field("", title="Cdn")
    """
    CDN domain
    """
    cdn_id: str | None = Field("", title="Cdn Id")
    """
    CDN ID
    """
    hosted: bool | None = Field(False, title="Hosted")
    """
    Does metablock run DNS for the domain of the space? When false the space provides its own DNS records.
    """
    name: str = Field(..., title="Name")
    """
    Space unique name - must be a slug
    """
    domain: str = Field(..., title="Domain")
    """
    Domain name
    """


class SpaceExtension(BaseModel):
    id: str = Field(..., title="Id")
    """
    Space Extension ID
    """
    space_id: str = Field(..., title="Space Id")
    """
    Space ID
    """
    space_name: str = Field(..., title="Space Name")
    """
    Space name
    """
    extension_id: str = Field(..., title="Extension Id")
    """
    Extension ID
    """
    config: dict[str, Any] = Field(..., title="Config")
    """
    Extension configuration
    """
    name: str = Field(..., title="Name")
    """
    Extension name
    """


class SpaceNameServers(BaseModel):
    domain: str = Field(..., title="Domain")
    """
    Domain name of the space
    """
    name_servers: list[str] | None = Field(None, title="Name Servers")
    """
    Authoritative nameservers to configure at the registrar of the domain. Empty when there is nothing to configure: the space is not hosted by metablock, its domain is pending, or its records are in the zone of a parent domain.
    """
    zone: str | None = Field("", title="Zone")
    """
    Domain of the DNS zone holding the records of the space: its own domain or a parent domain, empty when there is no zone
    """


class SpaceRecord(BaseModel):
    name: str = Field(..., title="Name")
    """
    Fully qualified name of the record
    """
    type: DnsRecordType
    """
    Type of the record
    """
    ttl: int | None = Field(None, title="Ttl")
    """
    Time to live in seconds, empty for a record pointing at Metablock which takes the time to live of its target
    """
    values: list[str] | None = Field(None, title="Values")
    """
    Values of the record
    """
    block: str | None = Field("", title="Block")
    """
    Name of the block using the record, empty when no block uses it
    """
    block_id: str | None = Field("", title="Block Id")
    """
    ID of the block using the record, empty when no block uses it
    """
    editable: bool = Field(..., title="Editable")
    """
    Can the record be deleted? False for a record used by a block, for the NS and SOA records of the domain and for the records under the domain of another hosted space
    """


class SpaceRecordCreate(BaseModel):
    name: str = Field(..., title="Name")
    """
    Fully qualified name of the record: the domain of the space or a name under it
    """
    type: DnsRecordType
    """
    Type of the record
    """
    ttl: int | None = Field(300, ge=0, le=172800, title="Ttl")
    """
    Time to live in seconds
    """
    values: list[str] = Field(..., min_length=1, title="Values")
    """
    Values of the record. A TXT value is the text itself, without quotes
    """


class SpaceRecordUpdate(BaseModel):
    ttl: int | None = Field(300, ge=0, le=172800, title="Ttl")
    """
    Time to live in seconds
    """
    values: list[str] = Field(..., min_length=1, title="Values")
    """
    Values of the record, replacing the current ones. A TXT value is the text itself, without quotes
    """


class SpaceUpdate(BaseModel):
    cdn: str | None = Field("", title="Cdn")
    """
    CDN domain
    """
    cdn_id: str | None = Field("", title="Cdn Id")
    """
    CDN ID
    """
    hosted: bool | None = Field(False, title="Hosted")
    """
    Does metablock run DNS for the domain of the space? When false the space provides its own DNS records.
    """


class SpaceVerification(BaseModel):
    domain: str = Field(..., title="Domain")
    """
    Domain name of the space
    """
    domain_status: DomainStatus
    """
    Status of the domain
    """
    type: DnsRecordType | None = DnsRecordType.txt
    """
    Type of the record to publish
    """
    name: str | None = Field("", title="Name")
    """
    Fully qualified name of the record to publish, empty when the domain is verified
    """
    value: str | None = Field("", title="Value")
    """
    Value of the record to publish, empty when the domain is verified
    """


class StripPrefixConfig(BaseModel):
    prefix: str = Field(..., title="Prefix")
    """
    Start of the paths of the route, removed from the path sent to the upstream
    """


class StripPrefixPlugin(BaseModel):
    """
    The route sends its requests to the upstream without the prefix of
    their path

    A request to `<prefix>/v1/orders` reaches the upstream at `/v1/orders`.
    Every path of the route starts with the prefix.
    """

    name: Literal["strip-prefix"] = Field("strip-prefix", title="Name")
    config: StripPrefixConfig
    """
    The prefix removed
    """


class UpdateBlockExtension(BaseModel):
    config: dict[str, Any] | None = Field(None, title="Config")
    """
    Extension configuration of the block
    """


class UpdateOrg(BaseModel):
    """
    Fields of an organization which can be changed after creation

    The short name is left out on purpose: it is the slug organizations are
    addressed by. The status is a account lifecycle field, managed by the admin
    API rather than by the members of the organization.
    """

    email: str | None = Field("", title="Email")
    """
    Email address of the organization
    """
    full_name: str | None = Field("", title="Full Name")
    """
    Full name of the organization
    """
    registered_name: str | None = Field("", title="Registered Name")
    """
    Registered name of the organization
    """
    registration_number: str | None = Field("", title="Registration Number")
    """
    Registration number of the organization
    """
    country: str | None = Field("", title="Country")
    """
    Country of the organization as an ISO 3166-1 alpha-2 code
    """
    address: str | None = Field("", title="Address")
    """
    Address of the organization
    """
    website: str | None = Field("", title="Website")
    """
    Website of the organization
    """
    login_days: int | None = Field(14, ge=1, le=14, title="Login Days")
    """
    Days a command line login of a member lasts. The shortest among the organizations of the member applies
    """


class UpdateRoleNamedPermissionsMetablockPermission(BaseModel):
    description: str | None = Field("", max_length=256, title="Description")
    """
    Role description
    """
    permissions: list[MetablockPermission] | None = Field(None, title="Permissions")
    """
    List of permissions for this role
    """


class User(BaseModel):
    id: str = Field(..., title="Id")
    """
    User unique ID
    """
    country: str | None = Field("", title="Country")
    """
    User country
    """
    twofactor: bool | None = Field(False, title="Twofactor")
    """
    User two factor authentication
    """
    first_name: str | None = Field("", title="First Name")
    """
    User first name
    """
    last_name: str | None = Field("", title="Last Name")
    """
    User last name
    """
    email: str = Field(..., title="Email")
    """
    User email
    """
    mobile_phone: str | None = Field("", title="Mobile Phone")
    """
    User mobile phone
    """
    mail_mailing_list: bool | None = Field(True, title="Mail Mailing List")
    """
    The user receives the mailing list
    """
    mail_datasets: bool | None = Field(True, title="Mail Datasets")
    """
    The user receives emails about their datasets
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    User creation date
    """
    activated: AwareDatetime | None = Field(None, title="Activated")
    """
    When the account first became active
    """
    status: AccountStatus
    """
    User account status
    """
    reason: str | None = Field("", title="Reason")
    """
    Why the user asked to join the waiting list
    """


class UserProfileUpdate(BaseModel):
    """
    The fields a user can update on their own profile
    """

    first_name: str | None = Field(None, title="First Name")
    """
    User first name
    """
    last_name: str | None = Field(None, title="Last Name")
    """
    User last name
    """
    country: str | None = Field(None, title="Country")
    """
    User country as an ISO 3166-1 alpha-2 code
    """
    mobile_phone: str | None = Field(None, title="Mobile Phone")
    """
    User mobile phone
    """
    mail_mailing_list: bool | None = Field(None, title="Mail Mailing List")
    """
    Receive the mailing list
    """
    mail_datasets: bool | None = Field(None, title="Mail Datasets")
    """
    Receive emails about the user's datasets
    """


class UserType(StrEnum):
    """
    Who a user is: a person, or an app authenticating with its identities
    """

    user = "user"
    app = "app"


class ValidationError(BaseModel):
    loc: list[str | int] = Field(..., title="Location")
    msg: str = Field(..., title="Message")
    type: str = Field(..., title="Error Type")
    input: Any | None = Field(None, title="Input")
    ctx: dict[str, Any] | None = Field(None, title="Context")


class Zone(StrEnum):
    """
    Geographic location where a server runs

    | zone | location |
    |---|---|
    | `virginia` | United States, East |
    | `oregon` | United States, West |
    | `ireland` | Europe, Ireland |
    | `london` | Europe, United Kingdom |
    | `frankfurt` | Europe, Germany |
    | `sweden` | Europe, Sweden |
    | `tokyo` | Asia Pacific, Japan |
    | `singapore` | Asia Pacific, Singapore |
    | `sydney` | Asia Pacific, Australia |
    """

    virginia = "virginia"
    oregon = "oregon"
    ireland = "ireland"
    london = "london"
    frankfurt = "frankfurt"
    sweden = "sweden"
    tokyo = "tokyo"
    singapore = "singapore"
    sydney = "sydney"


class Account(BaseModel):
    """
    The account of an organization with a provider
    """

    id: int = Field(..., title="Id")
    """
    Account unique ID
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization holding the account
    """
    provider: str = Field(..., title="Provider")
    """
    Provider the account is held with
    """
    provider_account_id: str = Field(..., title="Provider Account Id")
    """
    Account id given by the provider
    """
    provider_account_name: str = Field(..., title="Provider Account Name")
    """
    Account name given by the provider
    """
    demo: bool = Field(..., title="Demo")
    """
    Demo account if true
    """
    status: AccountStatus
    """
    Account status
    """
    created_at: AwareDatetime = Field(..., title="Created At")
    """
    When the account was created
    """
    version: int | None = Field(1, title="Version")
    """
    Version of the account, raised by every change to the account or to its api keys
    """


class AiAgent(BaseModel):
    """
    An agent of an organization, with its current version
    """

    id: str = Field(..., title="Id")
    """
    Agent unique ID
    """
    name: str = Field(..., title="Name")
    """
    Name of the agent shown to users
    """
    description: str = Field(..., title="Description")
    """
    What the agent does
    """
    space_id: str = Field(..., title="Space Id")
    """
    Space the agent belongs to
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization owning the agent
    """
    public: bool = Field(..., title="Public")
    """
    Whether every organization can use the agent, otherwise only the organization owning it
    """
    enabled: bool = Field(..., title="Enabled")
    """
    Whether users can see the agent and start sessions with it
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the agent was created
    """
    version: AiAgentVersion
    """
    Current version, the one new sessions start on
    """


class AiAgentCreate(BaseModel):
    name: str = Field(..., max_length=64, min_length=1, title="Name")
    """
    Name of the agent shown to users, unique within the organization
    """
    description: str | None = Field("", title="Description")
    """
    What the agent does
    """
    public: bool | None = Field(False, title="Public")
    """
    Whether every organization can use the agent, otherwise only the organization creating it
    """
    version: AiAgentVersionCreate
    """
    First version of the agent
    """


class AiModelSummary(BaseModel):
    """
    What a model is good at, from its model card
    """

    summary: str = Field(..., title="Summary")
    """
    One or two sentences on what the model is and what it is for
    """
    best_for: list[str] | None = Field(None, title="Best For")
    """
    Short tags of the work the model is best at, such as coding
    """
    not_good_for: list[str] | None = Field(None, title="Not Good For")
    """
    Short tags of the work the model is not suited to, empty when the model card does not say
    """
    speed: ModelSpeed | None = ModelSpeed.unspecified
    """
    How fast the model answers compared to other models, unspecified when the model card does not say
    """
    reasoning: bool | None = Field(False, title="Reasoning")
    """
    Whether the model supports reasoning
    """
    context_window: ContextWindow | None = Field(None, title="Context Window")
    """
    Tokens of the context window
    """
    max_output_tokens: MaxOutputTokens | None = Field(None, title="Max Output Tokens")
    """
    Maximum tokens of a response
    """


class AppDeployment(BaseModel):
    id: str = Field(..., title="Id")
    """
    Deployment unique ID
    """
    app_id: str = Field(..., title="App Id")
    """
    Application the deployment ships
    """
    name: str | None = Field("", title="Name")
    """
    Name of the deployment
    """
    tag: str = Field(..., title="Tag")
    """
    Tag of the image shipped by the deployment
    """
    revision: int = Field(..., title="Revision")
    """
    Revision of the application the deployment produced
    """
    state: DeploymentState | None = DeploymentState.unspecified
    """
    Deployment state
    """
    status_message: str | None = Field("", title="Status Message")
    """
    Why the deployment is in its current state - empty unless it failed, such as the tag not being found in the repository
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    Deployment creation timestamp
    """


class AppIdentity(BaseModel):
    provider: IdentityProvider
    """
    Identity provider issuing the tokens of the identity
    """
    subject: str = Field(..., min_length=1, title="Subject")
    """
    Exact subject of the tokens, such as the ARN of an IAM role, a service account or a GitHub repository. For the `metablock` provider it is the ID of the app
    """
    id: str = Field(..., title="Id")
    """
    Identity unique ID
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the identity was added
    """


class AppJob(BaseModel):
    """
    A job started from a job application, as long as the server knows it

    A job is known while it runs and for about an hour after it stops. After
    that it is gone, and reading it is a not found.
    """

    id: str = Field(..., title="Id")
    """
    Job unique ID
    """
    app_id: str = Field(..., title="App Id")
    """
    Job application the job was started from
    """
    tag: str = Field(..., title="Tag")
    """
    Tag of the image the job started with
    """
    revision: int = Field(..., title="Revision")
    """
    Revision of the application the job started with
    """
    command: list[str] | None = Field(None, title="Command")
    """
    Command the job was started with, empty for the one of the application
    """
    env: dict[str, str] | None = Field(None, title="Env")
    """
    Environment variables the job added to the ones of the application
    """
    state: JobState | None = JobState.unspecified
    """
    Job state
    """
    exit_code: int | None = Field(None, title="Exit Code")
    """
    Code the replica exited with - absent until it has exited
    """
    status_message: str | None = Field("", title="Status Message")
    """
    Why the job is in its current state - empty unless it failed or was stopped, such as the image failing to be pulled
    """
    created: AwareDatetime | None = Field(None, title="Created")
    """
    When the job was started
    """
    started: AwareDatetime | None = Field(None, title="Started")
    """
    When the replica of the job started
    """
    stopped: AwareDatetime | None = Field(None, title="Stopped")
    """
    When the replica of the job stopped
    """


class BlockEntry(BaseModel):
    id: str = Field(..., title="Id")
    """
    Block ID
    """
    name: str = Field(..., title="Name")
    """
    Block name
    """
    space: Space
    """
    Space object
    """
    api_url: str | None = Field(None, title="Api Url")
    """
    API URL of the block
    """
    full_name: str = Field(..., title="Full Name")
    """
    Full name of the block
    """
    html: bool = Field(..., title="Html")
    """
    Is the block an HTML block?
    """
    root: bool = Field(..., title="Root")
    """
    Is the block a root block?
    """
    use_cdn: bool = Field(..., title="Use Cdn")
    """
    Should the block use CDN?
    """
    acme: bool | None = Field(False, title="Acme")
    """
    Does the API issue and renew the TLS certificate of the domain?
    """
    access: BlockAccess | None = BlockAccess.public
    """
    Who can reach the pages served by the block
    """
    domain: str = Field(..., title="Domain")
    """
    Domain of the block
    """
    subdomain: str | None = Field(None, title="Subdomain")
    """
    Part of the domain of the block before the domain of the space, empty when it is the name of the block
    """
    url: str = Field(..., title="Url")
    """
    The URL for the block
    """


class BodyCreateDeployment(BaseModel):
    bundle: str = Field(
        ...,
        json_schema_extra={"contentMediaType": "application/octet-stream"},
        title="Bundle",
    )
    env: Env
    name: str | None = Field("", title="Name")


class CreateAppIdentity(BaseModel):
    provider: IdentityProvider
    """
    Identity provider issuing the tokens of the identity
    """
    subject: str = Field(..., min_length=1, title="Subject")
    """
    Exact subject of the tokens, such as the ARN of an IAM role, a service account or a GitHub repository. For the `metablock` provider it is the ID of the app
    """


class Deployment(BaseModel):
    id: str = Field(..., title="Id")
    """
    Deployment ID
    """
    block_id: str = Field(..., title="Block Id")
    """
    Block ID
    """
    env: Env
    """
    Environment
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    Deployment creation date
    """
    name: str | None = Field("", title="Name")
    """
    Deployment name
    """
    url: str = Field(..., title="Url")
    """
    The URL for the deployment
    """


class FileSystem(BaseModel):
    id: str = Field(..., title="Id")
    """
    File system unique ID
    """
    name: str = Field(..., title="Name")
    """
    File system name
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization owning the file system
    """
    zone: Zone
    """
    Geographic location of the file system
    """
    server_id: str | None = Field("", title="Server Id")
    """
    Server the file system is attached to, empty when detached
    """
    server_name: str | None = Field("", title="Server Name")
    """
    Name of the server the file system is attached to
    """
    state: FileSystemState | None = FileSystemState.unspecified
    """
    File system state
    """
    status_message: str | None = Field("", title="Status Message")
    """
    Why the file system is in its state - the reason it failed, empty when there is nothing to report
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    File system creation timestamp
    """


class FileSystemCreate(BaseModel):
    server: str | None = Field(None, title="Server")
    """
    ID or name of the server the file system is attached to, in the same zone. Attaching it to another server moves it there, and null detaches it
    """
    name: str = Field(..., title="Name")
    """
    File system name - must be a slug, unique within the organization. It cannot be changed later
    """
    zone: Zone
    """
    Geographic location of the file system
    """


class HTTPValidationError(BaseModel):
    detail: list[ValidationError] | None = Field(None, title="Detail")


class InstanceMetrics(BaseModel):
    instance_id: str = Field(..., title="Instance Id")
    """
    ID of the machine running the instance
    """
    points: list[InstanceMetricsPoint] = Field(..., title="Points")
    """
    CPU and memory over time, oldest first
    """


class JWT(BaseModel):
    jwt: str = Field(..., title="Jwt")
    """
    JSON Web Token
    """
    user: User
    """
    User information
    """


class Peering(BaseModel):
    id: str = Field(..., title="Id")
    """
    Peering unique ID
    """
    server1_id: str = Field(..., title="Server1 Id")
    """
    First server ID
    """
    server1_name: str = Field(..., title="Server1 Name")
    """
    First server name
    """
    server2_id: str = Field(..., title="Server2 Id")
    """
    Second server ID
    """
    server2_name: str = Field(..., title="Server2 Name")
    """
    Second server name
    """
    connection_id: str | None = Field("", title="Connection Id")
    """
    ID of the network connection - available once established
    """
    state: PeeringState | None = PeeringState.unspecified
    """
    Peering connection state
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    Peering creation timestamp
    """


class Provider(BaseModel):
    """
    An outside service organizations hold accounts with
    """

    id: str = Field(..., max_length=32, title="Id")
    """
    Provider name, such as binance, fmp or anthropic
    """
    kind: ProviderKind | None = ProviderKind.unspecified
    """
    Kind of service, such as exchange or data
    """
    description: str | None = Field("", title="Description")
    """
    Provider description
    """
    url: str | None = Field("", title="Url")
    """
    Provider website
    """
    api_key_schema: dict[str, Any] | None = Field(None, title="Api Key Schema")
    """
    JSON schema of the credentials of an account
    """


class Plugins(
    RootModel[
        KeyAuthPlugin | JwtPlugin | AclPlugin | RedirectPlugin | StripPrefixPlugin
    ]
):
    root: KeyAuthPlugin | JwtPlugin | AclPlugin | RedirectPlugin | StripPrefixPlugin = (
        Field(..., discriminator="name")
    )


class Route(BaseModel):
    name: str = Field(..., title="Name")
    """
    Route name
    """
    paths: list[str] | None = Field(None, title="Paths")
    """
    List of paths for the route
    """
    methods: list[HttpMethod] | None = Field(None, title="Methods")
    """
    List of methods for the route
    """
    hosts: list[str] | None = Field(None, title="Hosts")
    """
    List of hosts for the route
    """
    protocols: list[str] | None = Field(None, title="Protocols")
    """
    List of protocols for the route
    """
    plugins: list[Plugins] | None = Field(None, title="Plugins")
    """
    List of plugins for the route
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    An optional set of strings
    """
    strip_path: bool | None = Field(False, title="Strip Path")
    """
    Should the path be stripped from the request
    """
    preserve_host: bool | None = Field(True, title="Preserve Host")
    """
    Should the host be preserved from the request
    """
    https_redirect_status_code: int | None = Field(
        301, title="Https Redirect Status Code"
    )
    """
    HTTP status code for redirecting to HTTPS
    """
    upstream: AnyUrl = Field(..., title="Upstream")
    """
    URL of the service receiving the requests of the route
    """


class RouteDetails(BaseModel):
    name: str = Field(..., title="Name")
    """
    Route name
    """
    paths: list[str] | None = Field(None, title="Paths")
    """
    List of paths for the route
    """
    methods: list[HttpMethod] | None = Field(None, title="Methods")
    """
    List of methods for the route
    """
    hosts: list[str] | None = Field(None, title="Hosts")
    """
    List of hosts for the route
    """
    protocols: list[str] | None = Field(None, title="Protocols")
    """
    List of protocols for the route
    """
    plugins: list[Plugins] | None = Field(None, title="Plugins")
    """
    List of plugins for the route
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    An optional set of strings
    """
    strip_path: bool | None = Field(False, title="Strip Path")
    """
    Should the path be stripped from the request
    """
    preserve_host: bool | None = Field(True, title="Preserve Host")
    """
    Should the host be preserved from the request
    """
    https_redirect_status_code: int | None = Field(
        301, title="Https Redirect Status Code"
    )
    """
    HTTP status code for redirecting to HTTPS
    """
    upstream: AnyUrl = Field(..., title="Upstream")
    """
    URL of the service receiving the requests of the route
    """
    id: str = Field(..., title="Id")
    """
    Route ID
    """


class Server(BaseModel):
    instance_type: InstanceType | None = None
    """
    Instance type of the server machines
    """
    spot: bool | None = Field(False, title="Spot")
    """
    Use interruptible instances rather than dedicated ones
    """
    architectures: list[Architecture] | None = Field(
        None, min_length=1, title="Architectures"
    )
    """
    CPU architectures of the machines of the server. A server with more than one launches whichever machine has capacity, so the images of its applications must be built for each of them. Takes effect when the machines are next replaced
    """
    size_min: int | None = Field(1, ge=0, title="Size Min")
    """
    Number of instances the server always runs. A server with a minimum of 0 runs no instance while none of its applications is running
    """
    size_max: int | None = Field(1, ge=1, title="Size Max")
    """
    Largest number of instances of the server. The server adds an instance, up to this number, when an application does not fit on the running ones, and removes the instances left empty
    """
    suspended: bool | None = Field(False, title="Suspended")
    """
    Stop the machines of the server without releasing it - the network, the address range and the connections to other servers are kept, and the server runs its instances again when resumed
    """
    name: str = Field(..., title="Name")
    """
    Server name - must be a slug, unique within the organization
    """
    zone: Zone
    """
    Geographic location of the server
    """
    cidr: str | None = Field("", title="Cidr")
    """
    Private address range of the server network - allocated when it is not given, required for an unmanaged server, which brings the range of the network it registers. Supply one for a managed server only to fit a numbering plan of your own: it must be a /26 or larger, and it cannot overlap the range of another server, since any two servers of an organization can be connected
    """
    managed: bool | None = Field(True, title="Managed")
    """
    Whether the server resources are created and removed with it. An unmanaged server registers a network which exists already, so it can take part in a peering connection
    """
    network_id: str | None = Field("", title="Network Id")
    """
    ID of the private network of the server - supplied at registration by an unmanaged server, created with a managed one
    """
    firewall_id: str | None = Field("", title="Firewall Id")
    """
    Firewall accepting traffic from peered servers - unmanaged servers only, the firewall of a managed server is created with it
    """
    id: str = Field(..., title="Id")
    """
    Server unique ID
    """
    org_id: str = Field(..., title="Org Id")
    """
    Organization ID
    """
    org_name: str = Field(..., title="Org Name")
    """
    Organization name
    """
    instance_group: str | None = Field("", title="Instance Group")
    """
    Name of the group managing the server instances - available once provisioned
    """
    namespace_id: str | None = Field("", title="Namespace Id")
    """
    Namespace the applications of the server are registered in, so they answer on a name rather than on the address of whichever machine is running them - available once provisioned
    """
    state: ServerState | None = ServerState.unspecified
    """
    Server state
    """
    status_message: str | None = Field("", title="Status Message")
    """
    Why the server is in its current state - empty unless something went wrong, such as the resources of the server failing to be created
    """
    file_systems: list[ServerFileSystem] | None = Field(None, title="File Systems")
    """
    File systems attached to the server, by name. Only the applications of the server can mount them
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    Server creation timestamp
    """


class ServerCreate(BaseModel):
    """
    What a caller may ask for

    The rules below are about the request only: a managed server is given a
    network once its resources are created, so ``Server`` reads back the
    references it did not supply here.
    """

    instance_type: InstanceType | None = None
    """
    Instance type of the server machines
    """
    spot: bool | None = Field(False, title="Spot")
    """
    Use interruptible instances rather than dedicated ones
    """
    architectures: list[Architecture] | None = Field(
        None, min_length=1, title="Architectures"
    )
    """
    CPU architectures of the machines of the server. A server with more than one launches whichever machine has capacity, so the images of its applications must be built for each of them. Takes effect when the machines are next replaced
    """
    size_min: int | None = Field(1, ge=0, title="Size Min")
    """
    Number of instances the server always runs. A server with a minimum of 0 runs no instance while none of its applications is running
    """
    size_max: int | None = Field(1, ge=1, title="Size Max")
    """
    Largest number of instances of the server. The server adds an instance, up to this number, when an application does not fit on the running ones, and removes the instances left empty
    """
    suspended: bool | None = Field(False, title="Suspended")
    """
    Stop the machines of the server without releasing it - the network, the address range and the connections to other servers are kept, and the server runs its instances again when resumed
    """
    name: str = Field(..., title="Name")
    """
    Server name - must be a slug, unique within the organization
    """
    zone: Zone
    """
    Geographic location of the server
    """
    cidr: str | None = Field("", title="Cidr")
    """
    Private address range of the server network - allocated when it is not given, required for an unmanaged server, which brings the range of the network it registers. Supply one for a managed server only to fit a numbering plan of your own: it must be a /26 or larger, and it cannot overlap the range of another server, since any two servers of an organization can be connected
    """
    managed: bool | None = Field(True, title="Managed")
    """
    Whether the server resources are created and removed with it. An unmanaged server registers a network which exists already, so it can take part in a peering connection
    """
    network_id: str | None = Field("", title="Network Id")
    """
    ID of the private network of the server - supplied at registration by an unmanaged server, created with a managed one
    """
    firewall_id: str | None = Field("", title="Firewall Id")
    """
    Firewall accepting traffic from peered servers - unmanaged servers only, the firewall of a managed server is created with it
    """


class ServerInstance(BaseModel):
    id: str = Field(..., title="Id")
    """
    Server instance unique ID
    """
    server_id: str = Field(..., title="Server Id")
    """
    Server the instance belongs to
    """
    instance_id: str = Field(..., title="Instance Id")
    """
    ID of the machine running the instance
    """
    state: ServerState | None = ServerState.unspecified
    """
    Instance state
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    Instance registration timestamp
    """
    terminated: AwareDatetime | None = Field(None, title="Terminated")
    """
    Timestamp when the instance was found gone from the server, empty while it is part of the server
    """
    launch_cause: str | None = Field("", title="Launch Cause")
    """
    Reason AWS gave for launching the instance, empty when unknown
    """
    terminate_cause: str | None = Field("", title="Terminate Cause")
    """
    Reason AWS gave for terminating the instance, empty when unknown or when the instance is still part of the server
    """


class AiModel(BaseModel):
    """
    A model agents and sessions run on
    """

    id: str = Field(..., title="Id")
    """
    Provider and model
    """
    region: str | None = Field(None, title="Region")
    """
    AWS region the model is called from, none when not on Bedrock
    """
    bedrock_id: str | None = Field(None, title="Bedrock Id")
    """
    Bedrock id of the model or inference profile called, none when not on Bedrock
    """
    description: str = Field(..., title="Description")
    """
    What the model is good at
    """
    summary: AiModelSummary | None = None
    """
    What the model is good at, field by field, none when unknown
    """
    enabled: bool = Field(..., title="Enabled")
    """
    Whether agents and sessions can use the model
    """
    created: AwareDatetime = Field(..., title="Created")
    """
    When the model was added
    """
    prices: ModelPrices
    """
    Current prices of the model
    """


class Block(BaseModel):
    id: str = Field(..., title="Id")
    """
    Block ID
    """
    name: str = Field(..., title="Name")
    """
    Block name
    """
    space: Space
    """
    Space object
    """
    api_url: str | None = Field(None, title="Api Url")
    """
    API URL of the block
    """
    full_name: str = Field(..., title="Full Name")
    """
    Full name of the block
    """
    html: bool = Field(..., title="Html")
    """
    Is the block an HTML block?
    """
    root: bool = Field(..., title="Root")
    """
    Is the block a root block?
    """
    use_cdn: bool = Field(..., title="Use Cdn")
    """
    Should the block use CDN?
    """
    acme: bool | None = Field(False, title="Acme")
    """
    Does the API issue and renew the TLS certificate of the domain?
    """
    access: BlockAccess | None = BlockAccess.public
    """
    Who can reach the pages served by the block
    """
    domain: str = Field(..., title="Domain")
    """
    Domain of the block
    """
    subdomain: str | None = Field(None, title="Subdomain")
    """
    Part of the domain of the block before the domain of the space, empty when it is the name of the block
    """
    routes: list[RouteDetails] | None = Field(None, title="Routes")
    """
    List of routes for the service
    """
    url: str = Field(..., title="Url")
    """
    The URL for the block
    """


class BlockCreate(BaseModel):
    html: bool | None = Field(False, title="Html")
    """
    Is the block an HTML block?
    """
    root: bool | None = Field(False, title="Root")
    """
    Is the block a root block?
    """
    use_cdn: bool | None = Field(False, title="Use Cdn")
    """
    Should the block use CDN?
    """
    acme: bool | None = Field(False, title="Acme")
    """
    Does the API issue and renew the TLS certificate of the domain?
    """
    access: BlockAccess | None = BlockAccess.public
    """
    Who can reach the pages served by the block
    """
    routes: list[Route] | None = Field(None, title="Routes")
    """
    List of routes for the block
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    An optional set of strings
    """
    name: str | None = Field("", title="Name")
    """
    Block unique name - must be a slug. It can be left out when the block has a subdomain, and is then taken from it
    """
    subdomain: str | None = Field(None, title="Subdomain")
    """
    Part of the block domain before the domain of the space, when it is not the name of the block: app.v2 serves the block at app.v2.<space domain>. Two slugs joined by a dot, and the name of the block is the same with the dot replaced by a dash, app-v2. It is set when the block is created and a root block cannot have one
    """


class BlockUpdate(BaseModel):
    html: bool | None = Field(False, title="Html")
    """
    Is the block an HTML block?
    """
    root: bool | None = Field(False, title="Root")
    """
    Is the block a root block?
    """
    use_cdn: bool | None = Field(False, title="Use Cdn")
    """
    Should the block use CDN?
    """
    acme: bool | None = Field(False, title="Acme")
    """
    Does the API issue and renew the TLS certificate of the domain?
    """
    access: BlockAccess | None = BlockAccess.public
    """
    Who can reach the pages served by the block
    """
    routes: list[Route] | None = Field(None, title="Routes")
    """
    List of routes for the block
    """
    tags: list[str] | None = Field(None, title="Tags")
    """
    An optional set of strings
    """

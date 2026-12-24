import json

import pytest
from click import Abort
from httpx2 import AsyncClient, MockTransport, Request, Response

from metablock import Metablock, MetablockResponseError
from metablock.cli import check_credentials

GITHUB = "https://token.example.com/idtoken?api-version=2.0"


@pytest.fixture
def github(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ACTIONS_ID_TOKEN_REQUEST_URL", GITHUB)
    monkeypatch.setenv("ACTIONS_ID_TOKEN_REQUEST_TOKEN", "bearer")


@pytest.fixture
def no_github(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ACTIONS_ID_TOKEN_REQUEST_URL", raising=False)
    monkeypatch.delenv("ACTIONS_ID_TOKEN_REQUEST_TOKEN", raising=False)


class Api:
    """GitHub and the API, recording the requests they receive"""

    def __init__(self, status: int = 200) -> None:
        self.status = status
        self.requests: list[Request] = []

    def __call__(self, request: Request) -> Response:
        self.requests.append(request)
        if request.url.host == "token.example.com":
            return Response(200, json=dict(value="github-token"))
        if request.url.path == "/v1/identity/token":
            return Response(self.status, json=dict(jwt="session"))
        return Response(200, json={})

    def client(self, auth_key: str = "") -> Metablock:
        session = AsyncClient(transport=MockTransport(self))
        return Metablock(auth_key=auth_key, session=session)


async def test_sign_in(github: None) -> None:
    api = Api()
    cli = api.client()
    await cli.get(f"{cli.url}/user")
    await cli.get(f"{cli.url}/user")
    # signed in once, before the first request
    token, exchange, *calls = api.requests
    assert dict(token.url.params) == {
        "api-version": "2.0",
        "audience": "api.metablock.io",
    }
    assert token.headers["authorization"] == "Bearer bearer"
    assert json.loads(exchange.content) == {"token": "github-token"}
    assert len(calls) == 2
    for call in calls:
        assert call.headers["cookie"] == "metablock-jwt=session"
        assert cli.auth_key_name not in call.headers
        # the token of the job is for GitHub only
        assert "authorization" not in call.headers


async def test_auth_key_first(github: None) -> None:
    api = Api()
    cli = api.client(auth_key="key")
    await cli.get(f"{cli.url}/user")
    (call,) = api.requests
    assert call.headers[cli.auth_key_name] == "key"
    assert "cookie" not in call.headers


async def test_no_identity(no_github: None) -> None:
    api = Api()
    cli = api.client()
    await cli.get(f"{cli.url}/countries")
    (call,) = api.requests
    assert "cookie" not in call.headers


async def test_identity_refused(github: None) -> None:
    api = Api(status=401)
    cli = api.client()
    with pytest.raises(MetablockResponseError) as exc:
        await cli.get(f"{cli.url}/user")
    assert exc.value.status == 401
    assert cli.session_jwt == ""


def test_cli_no_credentials(no_github: None) -> None:
    with pytest.raises(Abort):
        check_credentials("")
    check_credentials("key")


def test_cli_identity(github: None) -> None:
    check_credentials("")

from collections.abc import AsyncIterator

import httpx
import pytest
import respx

from app.integrations.odoo.client import OdooClient, OdooRPCError

ODOO_URL = "http://localhost:8069"


@pytest.fixture
async def client() -> AsyncIterator[OdooClient]:
    instance = OdooClient(
        url=ODOO_URL,
        database="odoo17",
        username="admin",
        password="admin",
    )
    yield instance
    await instance.close()


@pytest.mark.asyncio
@respx.mock
async def test_authenticate(client: OdooClient) -> None:
    route = respx.post(f"{ODOO_URL}/jsonrpc").mock(
        return_value=httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": 2},
        )
    )

    uid = await client.authenticate()

    assert uid == 2
    assert client.uid == 2
    assert route.called


@pytest.mark.asyncio
@respx.mock
async def test_authentication_failure(client: OdooClient) -> None:
    respx.post(f"{ODOO_URL}/jsonrpc").mock(
        return_value=httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": False},
        )
    )

    with pytest.raises(OdooRPCError, match="authentication failed"):
        await client.authenticate()


@pytest.mark.asyncio
async def test_execute_kw_requires_authentication(client: OdooClient) -> None:
    with pytest.raises(OdooRPCError, match="Authenticate before"):
        await client.execute_kw("res.partner", "search")


@pytest.mark.asyncio
@respx.mock
async def test_execute_kw(client: OdooClient) -> None:
    client.uid = 2

    route = respx.post(f"{ODOO_URL}/jsonrpc").mock(
        return_value=httpx.Response(
            200,
            json={"jsonrpc": "2.0", "id": 1, "result": [10, 11]},
        )
    )

    result = await client.execute_kw(
        "res.partner",
        "search",
        args=[[]],
    )

    assert result == [10, 11]
    assert route.called


@pytest.mark.asyncio
@respx.mock
async def test_rpc_error(client: OdooClient) -> None:
    respx.post(f"{ODOO_URL}/jsonrpc").mock(
        return_value=httpx.Response(
            200,
            json={
                "jsonrpc": "2.0",
                "id": 1,
                "error": {"message": "Access denied"},
            },
        )
    )

    with pytest.raises(OdooRPCError, match="Access denied"):
        await client.authenticate()

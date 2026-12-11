from typing import Any

import httpx


class OdooRPCError(Exception):
    """Raised when Odoo returns a JSON-RPC error."""


class OdooClient:
    """Async JSON-RPC client for Odoo 17."""

    def __init__(
        self,
        url: str,
        database: str,
        username: str,
        password: str,
        timeout: float = 10.0,
    ) -> None:
        self.url = url.rstrip("/")
        self.database = database
        self.username = username
        self.password = password
        self._http = httpx.AsyncClient(timeout=timeout)
        self._request_id = 0
        self.uid: int | None = None

    async def _rpc(self, service: str, method: str, args: list[Any]) -> Any:
        self._request_id += 1
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "service": service,
                "method": method,
                "args": args,
            },
            "id": self._request_id,
        }

        response = await self._http.post(f"{self.url}/jsonrpc", json=payload)
        response.raise_for_status()
        result = response.json()

        if "error" in result:
            raise OdooRPCError(str(result["error"]))

        return result.get("result")

    async def authenticate(self) -> int:
        """Authenticate and store the Odoo user ID."""
        result = await self._rpc(
            "common",
            "authenticate",
            [self.database, self.username, self.password, {}],
        )

        if not isinstance(result, int) or isinstance(result, bool):
            raise OdooRPCError("Odoo authentication failed")

        self.uid = result
        return result

    async def execute_kw(
        self,
        model: str,
        method: str,
        args: list[Any] | None = None,
        kwargs: dict[str, Any] | None = None,
    ) -> Any:
        """Execute a method on an Odoo model."""
        if self.uid is None:
            raise OdooRPCError("Authenticate before calling Odoo models")

        return await self._rpc(
            "object",
            "execute_kw",
            [
                self.database,
                self.uid,
                self.password,
                model,
                method,
                args or [],
                kwargs or {},
            ],
        )

    async def close(self) -> None:
        await self._http.aclose()

import httpx
from typing import Any
from crewai_tfagent.models.schemas import ModuleInfo


class MCPClient:
    def __init__(self, url: str):
        self.url = url
        self.client = httpx.AsyncClient(timeout=60.0)

    async def _call(self, method: str, params: dict = None) -> Any:
        payload = {"jsonrpc": "2.0", "id": 1, "method": method, "params": params or {}}
        resp = await self.client.post(self.url, json=payload)
        resp.raise_for_status()
        return resp.json()["result"]

    async def search_modules(
        self, query: str, private: bool = True
    ) -> list[ModuleInfo]:
        raw = await self._call("search_modules", {"query": query, "private": private})
        return [ModuleInfo(**m) for m in raw]

    async def create_workspace(self, name: str, vcs: dict) -> str:
        ws = await self._call(
            "create_workspace", {"name": name, "vcs": vcs, "tags": ["ai-agent"]}
        )
        return ws["id"]

    async def upload_config(self, ws_id: str, tarball_b64: str) -> str:
        return await self._call(
            "upload_configuration_version",
            {"workspace_id": ws_id, "tarball_base64": tarball_b64},
        )

    async def trigger_run(self, ws_id: str, message: str) -> str:
        run = await self._call(
            "trigger_run", {"workspace_id": ws_id, "message": message}
        )
        return run["id"]

    async def get_run_status(self, run_id: str) -> dict:
        return await self._call("get_run", {"run_id": run_id})

    async def get_plan(self, run_id: str) -> dict:
        return await self._call("get_plan", {"run_id": run_id})

    async def approve_run(self, run_id: str):
        await self._call("approve_run", {"run_id": run_id})

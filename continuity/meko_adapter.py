"""Meko adapter — READY TO PLUG IN, NOT YET LIVE.

No Meko credentials exist for this project yet, so nothing here has been
run against a real datapack. Do not claim otherwise in the submission.
Once Bonnie creates the free Meko Cloud account and an API key, set:

    MEKO_API_KEY=mko_tkn_...        (Settings > API Keys; shown once)
    MEKO_DATAPACK_ID=<datapack id>  (or datapack name)

and verify with datapack_list before trusting any other call.

Documented surface this targets (docs.mekodata.ai, checked 2026-12-29):
- MCP endpoint (one URL for every datapack): https://mcp.mekodata.ai/mcp
  Auth: Authorization: Bearer <key> + a User-Agent header (required).
  Pass datapack_id (or name) on each tool call.
- Tools: datapack_list/create/describe, memory_add, memory_search,
  memory_get_all, memory_update, memory_promote, knowledgebase_search,
  context_search, conversation_create, conversation_add_message.
- memory_promote is one-way: private record removed, content moves to
  shared knowledge / collective memory; owners/maintainers only; preview
  exact memories + explicit confirmation first. Our service layer already
  enforces that consent gate before this adapter is ever called.
- REST (subset): base https://api.mekodata.ai/api/v1 — POST /datapacks,
  GET /datapacks, POST /promote-memories, artifacts, knowledge uploads.
  Memory add/search and knowledge search stay on MCP.
- No general-purpose Python SDK; framework packages are temporal-meko and
  langchain-meko (PyPI). Plain MCP over HTTP is the documented path.
"""
from __future__ import annotations
import json, os, urllib.request

MCP_URL = os.environ.get("MEKO_MCP_URL", "https://mcp.mekodata.ai/mcp")
REST_BASE = os.environ.get("MEKO_REST_BASE", "https://api.mekodata.ai/api/v1")

class MekoNotConfigured(RuntimeError):
    pass

class MekoAdapter:
    def __init__(self, api_key: str | None = None, datapack_id: str | None = None):
        self.api_key = api_key or os.environ.get("MEKO_API_KEY")
        self.datapack_id = datapack_id or os.environ.get("MEKO_DATAPACK_ID")
        if not self.api_key:
            raise MekoNotConfigured(
                "MEKO_API_KEY is not set. Create a free account at "
                "https://cloud.mekodata.ai, generate a key under "
                "Settings > API Keys, and export it — never commit it.")

    # --- transport -------------------------------------------------------
    def _headers(self) -> dict:
        return {"Authorization": f"Bearer {self.api_key}",
                "User-Agent": "continuity-contextcon/0.1",
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream"}

    def call_tool(self, name: str, arguments: dict) -> dict:
        """One MCP tools/call over streamable HTTP (JSON-RPC 2.0)."""
        if self.datapack_id and "datapack_id" not in arguments:
            arguments = {**arguments, "datapack_id": self.datapack_id}
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                           "params": {"name": name, "arguments": arguments}}).encode()
        req = urllib.request.Request(MCP_URL, data=body, headers=self._headers())
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode()
        # Streamable HTTP may answer as SSE; take the last data: line.
        if raw.startswith("event:") or "\ndata:" in raw:
            raw = [ln[5:].strip() for ln in raw.splitlines()
                   if ln.startswith("data:")][-1]
        payload = json.loads(raw)
        if "error" in payload:
            raise RuntimeError(f"Meko MCP error: {payload['error']}")
        return payload.get("result", {})

    def rest(self, method: str, path: str, body: dict | None = None) -> dict:
        req = urllib.request.Request(
            REST_BASE + path, method=method,
            data=json.dumps(body).encode() if body else None,
            headers=self._headers())
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())

    # --- Continuity surface, mapped to documented Meko tools --------------
    def verify(self) -> dict:            # first call after credentials exist
        return self.call_tool("datapack_list", {})

    def memory_add(self, text: str, agent_id: str, conversation_id: str = "") -> dict:
        return self.call_tool("memory_add", {"text": text, "agent_id": agent_id,
                                             "conversation_id": conversation_id})

    def memory_search(self, query: str, agent_id: str, limit: int = 10) -> dict:
        return self.call_tool("memory_search", {"query": query, "agent_id": agent_id,
                                                "limit": limit})

    def context_search(self, query: str, agent_id: str) -> dict:
        return self.call_tool("context_search", {"query": query, "agent_id": agent_id})

    def memory_promote(self, memory_ids: list[str], agent_id: str,
                       conversation_id: str = "") -> dict:
        """One-way. Call ONLY after the service-layer consent gate passes."""
        return self.call_tool("memory_promote",
                              {"memory_ids": memory_ids, "agent_id": agent_id,
                               "conversation_id": conversation_id})

    def conversation_create(self, agent_id: str, session_id: str, title: str) -> dict:
        return self.call_tool("conversation_create",
                              {"agent_id": agent_id, "session_id": session_id,
                               "title": title})

    def conversation_add_message(self, conversation_id: str, agent_id: str,
                                 user_input: str, output: str,
                                 reasoning: str = "", plan: list | None = None) -> dict:
        """Saving the turn (with reasoning + plan) is what feeds Meko's
        decision traces — the audit trail judges will inspect."""
        return self.call_tool("conversation_add_message",
                              {"conversation_id": conversation_id, "agent_id": agent_id,
                               "input": user_input, "output": output,
                               "reasoning": reasoning, "plan": plan or []})

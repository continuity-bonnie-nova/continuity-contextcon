"""Local mock store — JSON file or in-memory. No network, no credentials.
Stands in for a Meko datapack during development and the offline demo."""
from __future__ import annotations
import json, os, re
from .models import Memory, Trace

class MockMemoryStore:
    def __init__(self, path: str | None = None):
        self.path = path
        self._memories: dict[str, Memory] = {}
        self._traces: list[Trace] = []
        if path and os.path.exists(path):
            data = json.load(open(path))
            self._memories = {m["id"]: Memory(**m) for m in data["memories"]}
            self._traces = [Trace(**t) for t in data["traces"]]

    def _save(self):
        if self.path:
            json.dump({"memories": [m.to_dict() for m in self._memories.values()],
                       "traces": [t.to_dict() for t in self._traces]},
                      open(self.path, "w"), indent=2)

    def add(self, memory: Memory) -> Memory:
        self._memories[memory.id] = memory; self._save(); return memory

    def get(self, memory_id: str) -> Memory | None:
        return self._memories.get(memory_id)

    def all(self) -> list[Memory]:
        return list(self._memories.values())

    def search(self, query: str) -> list[Memory]:
        words = set(re.findall(r"[a-z0-9]+", query.lower()))
        scored = []
        for m in self._memories.values():
            hits = len(words & set(re.findall(r"[a-z0-9]+", m.text.lower())))
            if hits >= 2: scored.append((hits, m))  # mock relevance floor
        return [m for _, m in sorted(scored, key=lambda x: -x[0])]

    def update(self, memory: Memory) -> Memory:
        self._memories[memory.id] = memory; self._save(); return memory

    def add_trace(self, trace: Trace) -> Trace:
        prev = self._traces[-1].hash if self._traces else ""
        self._traces.append(trace.seal(prev)); self._save(); return trace

    def traces(self) -> list[Trace]:
        return list(self._traces)

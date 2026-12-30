from __future__ import annotations
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
import hashlib, json, uuid

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"

@dataclass
class Memory:
    text: str
    owner: str                 # whose private memory this is
    created_by: str            # agent that wrote it
    id: str = field(default_factory=lambda: new_id("mem"))
    visibility: str = "private"        # private | shared
    status: str = "active"             # active | superseded
    supersedes: str | None = None      # id of the memory this correction replaces
    superseded_by: str | None = None
    source: str = "conversation"       # provenance label
    consent: dict | None = None        # {granted_by, at, scope} once shared
    created_at: str = field(default_factory=now)
    def to_dict(self): return asdict(self)

@dataclass
class Trace:
    agent: str
    action: str
    question: str
    retrieved: list            # memory ids actually used
    withheld: list             # ids that existed but consent/visibility blocked
    rule: str                  # plain-English rule that decided it
    outcome: str
    id: str = field(default_factory=lambda: new_id("trace"))
    at: str = field(default_factory=now)
    prev_hash: str = ""
    hash: str = ""
    def seal(self, prev_hash: str) -> "Trace":
        self.prev_hash = prev_hash
        payload = json.dumps({k: v for k, v in asdict(self).items() if k != "hash"},
                             sort_keys=True)
        self.hash = hashlib.sha256(payload.encode()).hexdigest()[:16]
        return self
    def explain(self) -> str:
        lines = [f"[{self.id}] {self.agent} — {self.action}",
                 f"  asked:    {self.question}",
                 f"  used:     {', '.join(self.retrieved) or 'nothing'}",
                 f"  withheld: {', '.join(self.withheld) or 'nothing'}",
                 f"  rule:     {self.rule}",
                 f"  outcome:  {self.outcome}",
                 f"  chain:    {self.prev_hash or 'genesis'} -> {self.hash}"]
        return "\n".join(lines)
    def to_dict(self): return asdict(self)

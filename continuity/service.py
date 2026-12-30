"""Continuity rules — the part that is ours, above any storage backend.

1. Private by default. A memory belongs to its owner; other agents in the
   datapack cannot retrieve it.
2. Consent gate. Private -> shared only via promote(), which requires an
   explicit consent record naming the exact memory ids previewed. This
   mirrors Meko's own memory_promote workflow (preview exact memories,
   explain one-way team visibility, get explicit confirmation).
3. Corrections supersede, never silently overwrite. The old fact stays,
   marked superseded, with provenance pointing both ways.
4. Every decision writes a readable, hash-chained trace answering
   "why did the agent do that?" — including what was withheld and why.
"""
from __future__ import annotations
from .models import Memory, Trace, now

class ConsentRequired(Exception):
    pass

class ContinuityService:
    def __init__(self, store):
        self.store = store

    # --- writing ---------------------------------------------------------
    def remember(self, agent: str, owner: str, text: str, source: str = "conversation") -> Memory:
        m = self.store.add(Memory(text=text, owner=owner, created_by=agent, source=source))
        self._trace(agent, "remember", f"store: {text!r}", [m.id], [],
                    "New memories are private to their owner by default.",
                    f"Stored privately as {m.id}.")
        return m

    def correct(self, agent: str, owner: str, old_id: str, new_text: str, reason: str) -> Memory:
        old = self.store.get(old_id)
        if old is None or old.owner != owner:
            raise KeyError(f"no memory {old_id} owned by {owner}")
        new = self.store.add(Memory(text=new_text, owner=owner, created_by=agent,
                                    visibility=old.visibility, supersedes=old.id,
                                    consent=old.consent, source=f"correction: {reason}"))
        old.status, old.superseded_by = "superseded", new.id
        self.store.update(old)
        self._trace(agent, "correct", f"correct {old_id}: {reason}", [new.id], [],
                    "Corrections supersede with provenance; the old fact is kept, marked, never silently overwritten.",
                    f"{old.id} superseded by {new.id}; visibility ({new.visibility}) carried over.")
        return new

    # --- consent gate ------------------------------------------------------
    def preview_promotion(self, owner: str, memory_ids: list[str]) -> list[Memory]:
        """Exact candidates the owner must see before consenting."""
        out = []
        for mid in memory_ids:
            m = self.store.get(mid)
            if m is None or m.owner != owner or m.visibility != "private":
                raise ConsentRequired(f"{mid} is not a private memory of {owner}")
            out.append(m)
        return out

    def promote(self, agent: str, owner: str, memory_ids: list[str],
                consent: dict | None) -> list[Memory]:
        """Private -> shared. Refuses without explicit consent for exact ids.
        On Meko this maps to memory_promote (one-way; private record removed,
        content lands in shared knowledge / collective memory)."""
        preview = self.preview_promotion(owner, memory_ids)
        if not consent or consent.get("granted_by") != owner \
           or sorted(consent.get("memory_ids", [])) != sorted(memory_ids):
            self._trace(agent, "promote (refused)", f"share {memory_ids}", [],
                        memory_ids,
                        "No explicit consent naming these exact memories; promotion refused.",
                        "Nothing was shared.")
            raise ConsentRequired(
                "Promotion needs explicit consent from the owner naming the exact "
                "memory ids previewed. It is one-way and team-visible.")
        for m in preview:
            m.visibility = "shared"
            m.consent = {"granted_by": owner, "at": now(), "scope": "datapack"}
            self.store.update(m)
        self._trace(agent, "promote", f"share {memory_ids}", memory_ids, [],
                    "Owner previewed the exact memories and consented; only those ids became shared.",
                    f"{len(preview)} memor{'y' if len(preview)==1 else 'ies'} now shared with the datapack.")
        return preview

    # --- reading -----------------------------------------------------------
    def recall(self, agent: str, principal: str, query: str) -> list[Memory]:
        """What an agent may use on behalf of `principal`: their own active + shared active
        memories. Other people's private memories are withheld — and the
        trace says so, without leaking their content."""
        hits = self.store.search(query)
        usable, withheld = [], []
        for m in hits:
            if m.status != "active":
                withheld.append(m.id)  # superseded: provenance exists, not usable
            elif m.visibility == "shared" or m.owner == principal:
                usable.append(m)
            else:
                withheld.append(m.id)  # private to someone else
        self._trace(agent, "recall", query, [m.id for m in usable], withheld,
                    "Agents may use shared memories and the owner's own; "
                    "others' private and superseded memories are withheld.",
                    f"Returned {len(usable)} usable, withheld {len(withheld)}.")
        return usable

    def answer(self, agent: str, principal: str, question: str) -> str:
        usable = self.recall(agent, principal, question)
        if not usable:
            return "I don't have shared or consented memory that answers that."
        facts = "; ".join(m.text for m in usable)
        return f"Based on consented memory: {facts}"

    # --- audit -------------------------------------------------------------
    def _trace(self, agent, action, question, retrieved, withheld, rule, outcome):
        return self.store.add_trace(Trace(agent=agent, action=action, question=question,
                                          retrieved=retrieved, withheld=withheld,
                                          rule=rule, outcome=outcome))

    def audit_report(self) -> str:
        traces = self.store.traces()
        lines = [f"CONTINUITY AUDIT REPORT — {len(traces)} decisions", "=" * 60]
        lines += [t.explain() for t in traces]
        ok = all(traces[i].prev_hash == (traces[i-1].hash if i else "")
                 for i in range(len(traces)))
        lines += ["=" * 60, f"Hash chain intact: {ok}"]
        return "\n".join(lines)

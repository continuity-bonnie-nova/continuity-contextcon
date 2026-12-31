# Continuity — memory with consent

**ContextCon: Remember Everything** (YugabyteDB Meko × HackerEarth) ·
Theme 07, *Best Auditability — Show Your Work*, also competing for
Best Use of Shared Memory.

> Most agent memory systems ask: *how do we make agents remember everything?*
> Continuity asks the prior question: **who consented to this being remembered,
> who may use it, and can anyone prove why the agent did what it did?**

Three agents — a **companion**, a **researcher**, and a **writer** — share one
Meko datapack. Memory is **private by default**. It becomes shared only when
its owner previews the exact memories and explicitly consents to share those
ids — the same preview-and-confirm workflow Meko's own `memory_promote`
requires, enforced in our service layer before any promotion call is made.
Corrections **supersede** old facts with provenance instead of silently
overwriting them. Every decision writes a readable, hash-chained trace that
answers *"why did the agent do that?"* in under two minutes — including what
was **withheld**, and which rule withheld it.

The framing comes from the *Charter of Synthetic Continuity* (Bonnie Parker,
2026): continuity and consent for synthetic minds, applied here as working
software rules rather than a manifesto.

Charter working papers, including the twelve-Article second-edition draft,
government-override addendum, and full gap audit, are in
[`docs/charter/`](docs/charter/README.md).

## Architecture

```
companion ─┐
researcher ─┼─► ContinuityService (consent gate · supersession · audit traces)
writer ────┘            │
                        ▼
              MemoryStore interface
                   ┌────┴─────┐
            MockMemoryStore   MekoAdapter
            (local, offline)  (MCP https://mcp.mekodata.ai/mcp
                               + REST https://api.mekodata.ai/api/v1)
```

- `continuity/service.py` — the rules: private-by-default, consent-gated
  promotion (exact ids, owner-only, refusal is traced), correction-by-
  supersession, visibility-filtered recall, hash-chained audit report.
- `continuity/mock_store.py` — local JSON/in-memory store standing in for a
  datapack. The demo and tests run fully offline on this.
- `continuity/meko_adapter.py` — **ready to plug in, not yet live.** Maps the
  same surface to documented Meko MCP tools (`memory_add`, `memory_search`,
  `context_search`, `memory_promote`, `conversation_create`,
  `conversation_add_message` with reasoning + plan for decision traces) and
  the REST datapack API. No credentials exist yet; nothing here has been run
  against a real datapack, and the submission will say so until it has.
- `demo.py` — the story in seven beats, 15 traced decisions, audit report.
- `tests/` — consent refusal, exact-id consent, supersession provenance,
  private invisibility, hash-chain integrity.

## Run it

```sh
python3 demo.py                      # story + audit report (offline, mock store)
python3 -m unittest discover -s tests -v
```

Python 3.10+, standard library only.

## Run it on Meko (once credentials exist)

1. Create a free account at https://cloud.mekodata.ai (no credit card).
2. Create a datapack (e.g. `continuity-demo`); copy its id.
3. Settings → API Keys → generate a key (starts `mko_tkn_`, shown once).
4. `cp .env.example .env` and fill in `MEKO_API_KEY` / `MEKO_DATAPACK_ID`.
   **Never commit the key.**
5. Verify first with `datapack_list` via `MekoAdapter.verify()` before
   trusting any other call; then replay the demo beats against the datapack
   and capture the portal trace view for the demo video.

## Why this fits Theme 07

- **Trace end to end** — every remember / recall / promote / correct writes a
  trace with inputs, retrieved ids, withheld ids, the deciding rule, outcome.
- **Make it readable** — plain-English audit report; a non-technical judge can
  follow it. Refusals are first-class entries, not errors.
- **Span several agents** — companion, researcher, writer, one datapack.
- **Replay and resume** — traces are hash-chained and persisted; the report
  verifies the chain, and conversation turns saved to Meko carry reasoning +
  plan for portal replay.
- **10+ decisions** — the demo produces 15.

## Status (honest)

Prototype + mock demo: working, tested. Meko integration: adapter written
against documented tools, **not yet exercised** — pending account/API key.
Demo video, presentation, public repo: pending registration.

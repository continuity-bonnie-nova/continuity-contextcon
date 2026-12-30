# Research notes — ContextCon / Meko (checked 2026-12-29)

## ContextCon: Remember Everything
- Official pages: https://www.hackerearth.com/lp/challenges/contextcon and
  https://hackerearth.com/community/challenges/hackathon/contextcon-remember-everything
- Free, fully virtual, global. Developers anywhere, **18+**; students,
  professionals, indie builders welcome. **Teams of 1–4** (solo allowed).
- Registration asks: **name, email, company, LinkedIn profile, GitHub profile**.
- **Deadline: Jan 17, 2027, 9:30 AM Pacific** (landing page; some secondary
  listings say 11:59 PM PT — plan to the earlier time).
- Meko required as context layer; any model / MCP client allowed.
- Submission: demo video < 5 min, project presentation, working demo link,
  repository URL, setup/run instructions; optional architecture/Meko-usage/
  metrics docs. Submit via Submit Now → theme → Publish Now; editable
  until deadline.
- Judging: Use of Meko 30%, Impact 25%, Technical execution 20%,
  Innovation 15%, Presentation 10%. Prize pool $10,000 (grand $4,000,
  runner-up $2,500, second runner-up $1,500, Best Shared Memory $1,000,
  People's Choice $1,000). Note: the Facebook ad's "top 100 win $100"
  framing does not match the official five-award structure.
- Theme 07 Best Auditability — "Show Your Work": answer "why did the agent
  do that?" in 2 minutes; trace end to end, readable, span several agents,
  replay/resume. Secondary brief summaries expect 10+ decision traces and
  an audit report — our demo produces 15 traces + report.

## Meko (YugabyteDB)
- Docs: https://docs.mekodata.ai/ · MCP reference:
  https://docs.mekodata.ai/reference/mcp-server/ · Datapack REST API:
  https://docs.mekodata.ai/reference/datapack-api/ · Pricing:
  https://mekodata.ai/pricing/ · Source (Apache 2.0):
  https://github.com/yugabyte/meko
- Model: a **datapack** bundles private memory, shared knowledge,
  conversations, decision traces, artifacts — isolation unit; every tool
  call names `datapack_id` (or name). Private memories are per-user;
  promotion moves them to shared knowledge / collective memory.
- Free access: sign up at https://cloud.mekodata.ai — no credit card, no
  waitlist. Pricing page (checked today): 5 datapacks, 500 turns, 5,000
  memory adds, 500 searches of each type, 50 MB storage, 5 MB max file;
  **free allowances don't renew** (lifetime). Note docs/pricing numbers
  differ in places (MCP reference lists higher one-time quotas; datapack
  API errors mention 10 free datapacks) — budget to the smallest numbers
  and verify in-portal. Self-host alternative: open-source binary, Linux /
  Apple Silicon macOS 14+, local MCP + REST on port 7777.
- Auth: API key from Settings → API Keys, prefix `mko_tkn_`, shown once;
  send `Authorization: Bearer <key>` **and** a `User-Agent` header
  (missing UA is rejected). OAuth also supported for custom-connector
  clients. Installer (`npx @yugabytedb/meko-mcp`) exists for
  Cursor/Claude/Codex/Kiro/OpenCode, Node 20.18.1+.
- MCP endpoint: https://mcp.mekodata.ai/mcp (one URL, all datapacks).
  Tools include `datapack_list/create/describe`, `memory_add/search/
  get_all/update/delete_by_id/promote`, `knowledgebase_search`,
  `context_search` (memory + knowledge + conversations, bucketed results),
  `conversation_create/add_message` (input, output, reasoning, plan —
  feeds decision traces), artifacts, token tracking. Tool-level `scope`
  args are retired — don't send them.
- `memory_promote`: one-way, owners/maintainers only, private record
  removed, lands in shared knowledge + collective memory; documented
  workflow = preview exact memories, explain team visibility, explicit
  confirmation. This is the consent gate Continuity enforces in code.
- REST subset: base https://api.mekodata.ai/api/v1 (OpenAPI at
  https://api.mekodata.ai/openapi.json) — datapack CRUD, knowledge file
  upload (presigned URL flow), artifacts, `POST /promote-memories`.
  Memory add/search + knowledge search stay on MCP.
- SDKs: no general-purpose Python SDK. Framework packages:
  `temporal-meko` (PyPI/npm), `langchain-meko` (PyPI). Plain MCP over
  HTTP is the documented integration path — what our adapter uses.

## Registration checklist (Bonnie supplies; nothing submitted yet)
1. HackerEarth account + ContextCon registration: name, email, company
   (independent/creator framing if no company), LinkedIn profile URL,
   GitHub profile URL. Create GitHub/LinkedIn first if they don't exist.
2. Meko Cloud free account (same email is fine) → datapack → API key.
   Key goes in local `.env` only, never chat/repo/screenshots.
3. Public GitHub repo for this project (push after scrubbing — no keys,
   no private details; fictional demo data only).
4. Demo video < 5 min + presentation + working demo link (repo README
   run instructions; hosted demo optional if time).
5. Submit under Theme 07 before Jan 17, 2027 9:30 AM PT; publish early,
   edit until deadline.

## Risks
- Free-tier lifetime quotas: don't burn searches/adds in loops; demo
  script is ~15 decisions, well inside limits if run a handful of times.
- Docs/pricing quota numbers conflict — verify in portal, budget low.
- Promotion is irreversible: demo on fictional data only.
- Adapter untested until credentials exist: first session = verify
  (`datapack_list`), then one memory_add/search/promote round-trip,
  fix payload shapes from real responses before recording anything.
- Deadline time conflict (9:30 AM vs 11:59 PM PT): submit by Jan 16.

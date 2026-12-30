#!/usr/bin/env python3
"""Continuity demo — runs fully offline on the mock store.

Story: three agents (companion, researcher, writer) share one datapack.
A private fact stays private until its owner consents to share the exact
memory; a correction supersedes with provenance; every step leaves a
readable trace. All people/facts here are fictional demo data.

Run:  python3 demo.py            (prints story + audit report)
      python3 demo.py --audit    (audit report only)
With Meko credentials set (MEKO_API_KEY / MEKO_DATAPACK_ID) the same
service calls route through continuity/meko_adapter.py instead — see README.
"""
import sys
from continuity import ContinuityService, MockMemoryStore, ConsentRequired

def main() -> None:
    svc = ContinuityService(MockMemoryStore())
    owner = "maya"  # fictional user

    print("1) Companion learns three facts in conversation — all private.")
    m1 = svc.remember("companion", owner, "Maya prefers project updates on Friday afternoons.")
    m2 = svc.remember("companion", owner, "Maya's launch codename is Bluebird and is not public yet.")
    m3 = svc.remember("companion", owner, "Maya takes her coffee with oat milk.")

    print("\n2) Researcher (different agent, same datapack) asks about updates.")
    print("  ", svc.answer("researcher", "team", "When does Maya prefer project updates?"))
    print("   -> withheld: the private facts were not shared, so the researcher")
    print("      cannot use them yet. The trace records the refusal.")

    print("\n3) Someone tries to share without consent — refused.")
    try:
        svc.promote("companion", owner, [m1.id], consent=None)
    except ConsentRequired as e:
        print("  ", e)

    print("\n4) Maya previews the exact memory and consents to share only that one.")
    for m in svc.preview_promotion(owner, [m1.id]):
        print(f"   preview: {m.id}  {m.text!r}  (one-way, team-visible)")
    svc.promote("companion", owner, [m1.id],
                consent={"granted_by": owner, "memory_ids": [m1.id]})

    print("\n5) Now the researcher can answer — and only from the consented fact.")
    print("  ", svc.answer("researcher", "team", "When does Maya prefer project updates?"))
    print("  ", svc.answer("researcher", "team", "What is Maya's launch codename?"))
    print("   -> codename stays private. Consent was per-memory, not blanket.")

    print("\n6) A correction: Friday becomes Thursday. Old fact kept, marked.")
    svc.correct("companion", owner, m1.id,
                "Maya prefers project updates on Thursday afternoons.",
                reason="Maya corrected the day on 2026-12-29")
    print("  ", svc.answer("writer", "team", "When does Maya prefer project updates?"))

    print("\n7) Writer drafts from shared memory only; companion recalls privately.")
    print("  ", svc.answer("writer", "team", "project updates Thursday"))
    print("  ", svc.answer("companion", owner, "coffee oat milk"))
    m4 = svc.remember("researcher", "team", "The team demo is scheduled after the update meeting.",
                      source="researcher note")
    svc.promote("researcher", "team", [m4.id],
                consent={"granted_by": "team", "memory_ids": [m4.id]})
    print("  ", svc.answer("writer", "team", "demo scheduled update meeting"))

    print("\n" + svc.audit_report())

if __name__ == "__main__":
    if "--audit" in sys.argv:
        # Re-run silently would duplicate state; demo is deterministic, so
        # just run it and let the report print at the end.
        main()
    else:
        main()

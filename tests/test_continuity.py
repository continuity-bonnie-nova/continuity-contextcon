import sys, unittest
sys.path.insert(0, ".")
from continuity import ContinuityService, MockMemoryStore, ConsentRequired

class ContinuityTest(unittest.TestCase):
    def setUp(self):
        self.svc = ContinuityService(MockMemoryStore())

    def test_private_not_visible_to_other_agents(self):
        self.svc.remember("companion", "maya", "Maya prefers Friday updates.")
        # researcher acting for a different owner context sees nothing usable
        self.assertEqual(self.svc.recall("researcher", "someone-else", "Friday updates"), [])

    def test_promotion_requires_exact_consent(self):
        m = self.svc.remember("companion", "maya", "Maya prefers Friday updates.")
        with self.assertRaises(ConsentRequired):
            self.svc.promote("companion", "maya", [m.id], consent=None)
        with self.assertRaises(ConsentRequired):  # consent for wrong ids
            self.svc.promote("companion", "maya", [m.id],
                             consent={"granted_by": "maya", "memory_ids": ["mem_nope"]})
        self.svc.promote("companion", "maya", [m.id],
                         consent={"granted_by": "maya", "memory_ids": [m.id]})
        self.assertEqual(len(self.svc.recall("researcher", "someone-else", "Friday updates")), 1)

    def test_correction_supersedes_with_provenance(self):
        m = self.svc.remember("companion", "maya", "Updates on Friday.")
        new = self.svc.correct("companion", "maya", m.id, "Updates on Thursday.", "user corrected")
        old = self.svc.store.get(m.id)
        self.assertEqual(old.status, "superseded")
        self.assertEqual(old.superseded_by, new.id)
        self.assertEqual(new.supersedes, m.id)
        usable = self.svc.recall("writer", "maya", "Updates Thursday")
        self.assertEqual([u.text for u in usable], ["Updates on Thursday."])

    def test_audit_chain_and_trace_count(self):
        m = self.svc.remember("companion", "maya", "Fact one.")
        self.svc.promote("companion", "maya", [m.id],
                         consent={"granted_by": "maya", "memory_ids": [m.id]})
        self.svc.answer("researcher", "maya", "Fact")
        report = self.svc.audit_report()
        self.assertIn("Hash chain intact: True", report)
        self.assertGreaterEqual(len(self.svc.store.traces()), 3)

if __name__ == "__main__":
    unittest.main()

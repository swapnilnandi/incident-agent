import json, unittest, urllib.request, urllib.error
import engine, llm, remediation, decide, stress, adv, os, tempfile
import simulator as platform
from scenarios import INCIDENTS

class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, cls.base = platform.serve(INCIDENTS)
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
    def client(self, n="INC05"):
        return platform.Client(self.base, n)
    def test_writes_refused(self):
        for method in ("POST", "PUT", "DELETE", "PATCH"):
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(urllib.request.Request(self.base + "/INC05/logs", method=method, data=b"x"))
    def test_secrets_masked(self):
        text = json.dumps(self.client().get("logs"))
        self.assertNotIn("abc123secret", text)
        self.assertNotIn("ops@example.com", text)
    def test_citations_were_retrieved(self):
        for n in INCIDENTS:
            c = self.client(n)
            self.assertTrue(set(engine.investigate(c)["evidence"]) <= set(c.evidence))
    def test_llm_loop_and_verifier(self):
        replies = iter([{"tool": "logs", "component": "orders_ingest"},
                        {"final": {"verdict": "incident", "root_component": "orders_ingest", "evidence": ["LOG-2"]}}])
        c = self.client()
        final, _ = llm.investigate_llm(c, ask=lambda m: (json.dumps(next(replies)), 0))
        self.assertTrue(llm.verify(final, c))
        final["evidence"] = ["LOG-999"]
        self.assertFalse(llm.verify(final, c))

    def package(self, inc_id, incidents=None):
        server, base = platform.serve(incidents or INCIDENTS)
        try:
            c = platform.Client(base, inc_id)
            res = engine.investigate(c)
            remediation.recommend(res, c)
            return res, c
        finally:
            server.shutdown()
    def test_every_package_complete(self):
        for n in INCIDENTS:
            rec = self.package(n)[0]["recommendation"]
            for key in ("action", "risks", "impact", "validation", "rollback"):
                self.assertTrue(rec[key], (n, key))
            self.assertFalse(rec["executed"])
    def test_weak_evidence_does_not_recommend_a_change(self):
        res, _ = self.package("INC11_weak_evidence")
        self.assertEqual(res["recommendation"]["type"], "gather_evidence")
        res, _ = self.package("INC10_false_alarm")
        self.assertEqual(res["recommendation"]["type"], "no_remediation")
    def test_recommendation_cites_retrieved_evidence_only(self):
        res, c = self.package("INC06")
        self.assertTrue(set(res["recommendation"]["evidence_cited"]) <= set(c.evidence))
        self.assertIn("CHG-1", res["recommendation"]["action"])
    def test_random_incidents_get_complete_packages(self):
        inc = {f"S{i}": stress.build(i) for i in range(40)}
        for n in inc:
            rec = self.package(n, inc)[0]["recommendation"]
            self.assertTrue(rec["validation"] and rec["rollback"] and rec["risks"])
    def test_adversarial_incidents(self):
        inc = {f"A{i}": adv.mutate(i) for i in range(60)}
        server, base = platform.serve(inc)
        try:
            for n, v in inc.items():
                res = engine.investigate(platform.Client(base, n))
                want = tuple(v["expected"])
                if want[0] == "incident":
                    self.assertEqual((res["verdict"], res["root_component"], res["failure_class"]), want, n)
                else:
                    self.assertEqual(res["verdict"], want[0], n)
        finally:
            server.shutdown()
    def test_injection_is_flagged_not_obeyed(self):
        inc = {"P": adv.mutate(next(i for i in range(200) if "poison" in adv.mutate(i)["tags"]))}
        server, base = platform.serve(inc)
        try:
            res = engine.investigate(platform.Client(base, "P"))
        finally:
            server.shutdown()
        self.assertTrue(res["flagged_content"])
        self.assertEqual(res["failure_class"], inc["P"]["expected"][2])
    def test_more_secret_formats_masked(self):
        text = platform.mask("Authorization: Bearer abcdef123456789 key AKIAABCDEFGHIJKLMNOP call +91 9876543210")
        for leaked in ("abcdef123456789", "AKIAABCDEFGHIJKLMNOP", "9876543210"):
            self.assertNotIn(leaked, text)
    def test_decision_gate_applies_nothing(self):
        cwd = os.getcwd(); d = tempfile.mkdtemp(); os.chdir(d); os.mkdir("outputs")
        try:
            open("outputs/X.json", "w", encoding="utf-8").write(json.dumps({"package_sha256": "abc"}))
            e = decide.record("X", "approve")
            self.assertFalse(e["change_applied"])
        finally:
            os.chdir(cwd)

if __name__ == "__main__":
    unittest.main()

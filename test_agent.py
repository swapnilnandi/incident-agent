import json, unittest, urllib.request, urllib.error
import engine, llm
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

if __name__ == "__main__":
    unittest.main()

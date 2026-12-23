import importlib.util
import json
from datetime import timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_graph import run_graph, verify_passage
from agent_ops import audit
from knowledge_index import Index
from test_agent_ops import fixture, NOW

HAS_GRAPH = importlib.util.find_spec("langgraph") is not None


class GraphTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/"public").mkdir()
        for name, data in fixture(self.root).items():
            (self.root/"public"/name).write_text(json.dumps(data))
        self.doc = self.root/"AGENT_OPS.md"
        self.doc.write_text("Freshness scheduler snapshot provider forecast lock cutoff validation event identity.\n")
        self.index = Index(self.root)
        self.index.build(revision="a"*40)

    def test_exact_passage_review(self):
        row = self.index.search("freshness")[0]
        self.assertEqual(verify_passage(self.root,row)["source"],self.doc.name)
        for changes in ({"source":"../AGENT_OPS.md"},{"text":"invented evidence"},
                        {"start_line":2},{"sha256":"x"},{"revision":"bad"}):
            self.assertIsNone(verify_passage(self.root,{**row,**changes}))
        self.doc.write_text("changed")
        self.assertIsNone(verify_passage(self.root,row))

    def test_symlink_review_rejected(self):
        row = self.index.search("freshness")[0]
        self.doc.rename(self.root/"other.md")
        self.doc.symlink_to("other.md")
        self.assertIsNone(verify_passage(self.root,row))

    @unittest.skipUnless(HAS_GRAPH,"optional LangGraph must be installed")
    def test_actual_graph_fresh_and_immutable(self):
        before = {p.name:p.read_bytes() for p in (self.root/"public").iterdir()}
        with patch("agent_gateway.audit",return_value=audit(self.root,NOW)), patch("agent_gateway.probe") as probe:
            report = run_graph(self.root)
            probe.assert_not_called()
        self.assertEqual(report["status"],"OK")
        self.assertEqual(report["actions"],[])
        self.assertEqual([n["node"] for n in report["trace"]],["audit","plan","review","finish"])
        self.assertEqual(before,{p.name:p.read_bytes() for p in (self.root/"public").iterdir()})
        self.assertFalse((self.root/"backend_state"/"agent_ops.sqlite3").exists())
        self.assertEqual(report["usage"]["llm_calls"],0)

    @unittest.skipUnless(HAS_GRAPH,"optional LangGraph must be installed")
    def test_degraded_graph_and_independent_citations(self):
        with patch("agent_gateway.audit",return_value=audit(self.root,NOW+timedelta(hours=1))):
            report=run_graph(self.root)
        self.assertEqual(report["status"],"DEGRADED")
        self.assertEqual(report["actions"][0]["code"],"STALE_SOURCE_UNVERIFIED")
        self.assertGreater(report["review"]["accepted"],0)
        self.assertEqual(report["review"]["rejected"],0)
        self.assertNotIn("text",report["actions"][0]["evidence"][0])
        self.assertEqual(report["repairs_applied"],0)
        self.assertEqual(report["predictions_changed"],0)

    @unittest.skipUnless(HAS_GRAPH,"optional LangGraph must be installed")
    def test_stale_passage_rejected_and_unverified(self):
        stale=self.index.context("freshness",4000,2)
        self.doc.write_text("updated without rebuilding")
        # Inject a stale candidate to test the independent reviewer even though
        # the primary lexical index itself now fails closed.
        with patch("agent_gateway.audit",return_value=audit(self.root,NOW+timedelta(hours=1))), patch("knowledge_index.Index.context",return_value=stale):
            report=run_graph(self.root)
        self.assertEqual(report["review"]["accepted"],0)
        self.assertGreater(report["review"]["rejected"],0)
        self.assertEqual(report["actions"][0]["evidence_status"],"UNVERIFIED")

    @unittest.skipUnless(HAS_GRAPH,"optional LangGraph must be installed")
    def test_budget_and_failed_audit_routes(self):
        with patch("agent_gateway.audit",return_value=audit(self.root,NOW+timedelta(hours=1))):
            limited=run_graph(self.root,max_calls=1)
        self.assertEqual(limited["usage"]["tool_calls"],1)
        self.assertEqual(limited["actions"][0]["evidence_status"],"UNVERIFIED")
        with patch("agent_gateway.audit",side_effect=OSError("private path")):
            blocked=run_graph(self.root)
        self.assertEqual(blocked["status"],"BLOCKED")
        self.assertEqual([n["node"] for n in blocked["trace"]],["audit","finish"])
        self.assertNotIn("private path",str(blocked))

if __name__=="__main__":
    unittest.main()

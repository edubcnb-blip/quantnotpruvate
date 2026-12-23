from datetime import timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent_gateway import Gateway, Usage, triage, guidance, MAX_FREE_CALLS
from agent_ops import audit
from test_agent_ops import fixture, NOW
from knowledge_index import Index


class GatewayTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        (self.root/"public").mkdir()
        for name,data in fixture(self.root).items():
            (self.root/"public"/name).write_text(json.dumps(data))
        (self.root/"AGENT_OPS.md").write_text("Forecast lock cutoff validation. Freshness scheduler snapshots. Event identity.\n")
        Index(self.root).build()

    def test_reject_unknown_and_argument_injection(self):
        gateway=Gateway(self.root)
        for tool,args,error in [
            ("shell",{"command":"rm -rf /"},"TOOL_NOT_ALLOWED"),
            ("health_audit",{"path":"../../private"},"INVALID_ARGUMENTS"),
            ("health_audit",[],"INVALID_ARGUMENTS"),
            ("knowledge_search",{},"INVALID_ARGUMENTS"),
            ("knowledge_search",{"query":"x","limit":True},"INVALID_ARGUMENTS"),
            ("knowledge_context",{"query":"x","budget":99999},"INVALID_ARGUMENTS"),
            ("knowledge_search",{"query":"x"*401},"INVALID_ARGUMENTS")]:
            self.assertEqual(gateway.call(tool,args)["error"],error)
        self.assertEqual(gateway.usage.attempted,7)

    def test_budget_stops_before_execution(self):
        gateway=Gateway(self.root,Usage(max_calls=1,max_bytes=512))
        with patch("agent_gateway.audit") as mocked:
            mocked.return_value={"large":"x"*600}
            result=gateway.call("health_audit")
            self.assertEqual(result["error"],"OUTPUT_BUDGET_EXCEEDED")
            self.assertEqual(gateway.call("health_audit")["error"],"TOOL_BUDGET_EXHAUSTED")
            mocked.assert_called_once()
        self.assertEqual(gateway.usage.output_bytes,0)

    def test_unavailable_state_no_creation(self):
        (self.root/"backend_state"/"knowledge.sqlite3").unlink()
        g=Gateway(self.root)
        self.assertEqual(g.call("knowledge_status")["error"],"KNOWLEDGE_NOT_INDEXED")
        self.assertEqual(g.call("telemetry_history")["error"],"TELEMETRY_NOT_RECORDED")
        self.assertFalse(g.index.path.exists())
        self.assertFalse(g.memory.path.exists())

    def test_audit_and_record_persist_without_public_changes(self):
        before={p.name:p.read_bytes() for p in (self.root/"public").iterdir()}
        g=Gateway(self.root,record_audit=True)
        with patch("agent_gateway.audit",return_value=audit(self.root,NOW)):
            self.assertTrue(g.call("health_audit")["ok"])
        self.assertTrue(g.call("telemetry_history",{"limit":1})["result"])
        self.assertEqual(before,{p.name:p.read_bytes() for p in (self.root/"public").iterdir()})
        self.assertEqual(g.usage.snapshot()["paid_calls"],0)

    def test_probe_unauthorized_and_once_only(self):
        with patch("agent_gateway.probe") as p:
            self.assertEqual(Gateway(self.root).call("free_feed_probe")["error"],"FREE_PROBE_NOT_AUTHORIZED")
            p.assert_not_called()
            g=Gateway(self.root,allow_free_probe=True)
            p.return_value={"status":"OK","free_calls":5}
            self.assertTrue(g.call("free_feed_probe")["ok"])
            self.assertEqual(g.call("free_feed_probe")["error"],"FREE_PROBE_ALREADY_ATTEMPTED")
            p.assert_called_once_with(live=True)
            self.assertEqual(g.usage.free_reserved,MAX_FREE_CALLS)
            self.assertEqual(g.usage.free_calls,5)

    def test_probe_budget_reserved_after_exception(self):
        g=Gateway(self.root,allow_free_probe=True)
        with patch("agent_gateway.probe",side_effect=OSError("private path")) as p:
            r=g.call("free_feed_probe")
            self.assertFalse(r["ok"])
            self.assertNotIn("private path",str(r))
            self.assertEqual(g.call("free_feed_probe")["error"],"FREE_PROBE_ALREADY_ATTEMPTED")
            p.assert_called_once()
            self.assertEqual(g.usage.free_reserved,MAX_FREE_CALLS)

    def test_triage_stale_with_and_without_probe(self):
        report=audit(self.root,NOW+timedelta(hours=1))
        with patch("agent_gateway.audit",return_value=report):
            offline=triage(Gateway(self.root))
            with patch("agent_gateway.probe",return_value={"status":"OK","free_calls":5}):
                live=triage(Gateway(self.root,allow_free_probe=True))
        self.assertEqual(offline["status"],"DEGRADED")
        self.assertIn("STALE_SOURCE_UNVERIFIED",{a["code"] for a in offline["actions"]})
        self.assertIn("PUBLICATION_OR_SCHEDULER_SUSPECTED",{a["code"] for a in live["actions"]})
        self.assertEqual(live["predictions_changed"],0)
        self.assertTrue(any(a["evidence"] for a in live["actions"]))
        self.assertFalse(any("text" in r for a in live["actions"] for r in a["evidence"]))

    def test_triage_unknown_and_provider_failure(self):
        report=audit(self.root,NOW+timedelta(hours=1))
        self.assertIn("FREE_FEED_DEGRADED",{a["code"] for a in guidance(report,{"status":"BLOCKED"})})
        with patch("agent_gateway.audit",return_value=audit(self.root,NOW)), patch("agent_gateway.probe",side_effect=OSError):
            result=triage(Gateway(self.root,allow_free_probe=True))
        self.assertEqual(result["status"],"DEGRADED")
        self.assertEqual(result["free_feed"],None)

    def test_symlinked_state_rejected(self):
        path=self.root/"backend_state"/"agent_ops.sqlite3"
        path.symlink_to(self.root/"public"/"sports.json")
        with self.assertRaises(ValueError):
            Gateway(self.root)


if __name__=="__main__":
    unittest.main()

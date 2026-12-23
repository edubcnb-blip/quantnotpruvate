from pathlib import Path
import json
import sqlite3
import tempfile
import unittest

from knowledge_index import Index
from vector_index import VectorIndex, METHOD, compact, evaluate


class VectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.a=self.root/"AGENT_OPS.md"
        self.b=self.root/"AGENT_GATEWAY.md"
        self.c=self.root/"TORCH_RESEARCH.md"
        self.a.write_text("Forecast lock cutoff confirmation, historical timestamp validation. No retroactive repair.\n")
        self.b.write_text("Gateway tool budgets, MCP stdio client discovery. Evidence and context routing.\n")
        self.c.write_text("Torch neural challenger training, binary cross entropy, hidden layers. Prospective loss comparison.\n")
        self.index=VectorIndex(self.root)

    def test_build_and_persistent_source_evidence(self):
        result=self.index.build("b"*40)
        self.assertEqual(result["status"],"BUILT")
        self.assertEqual((result["documents"],result["passages"],result["provider_calls"]),(3,3,0))
        found=VectorIndex(self.root).search("torch neural training",1)
        self.assertEqual(found["status"],"OK")
        best=found["results"][0]
        self.assertEqual((best["source"],best["start_line"],best["end_line"],best["revision"]),("TORCH_RESEARCH.md",1,1,"b"*40))
        self.assertTrue(-1<=best["cosine"]<=1)
        self.assertEqual(self.index.build()["status"],"UNCHANGED")

    def test_stale_source_prevents_retrieval(self):
        self.index.build()
        self.a.write_text("changed engineering evidence")
        self.assertEqual(self.index.search("forecast")["status"],"STALE_INDEX")
        self.assertEqual(self.index.build()["status"],"BUILT")
        self.c.unlink()
        self.assertEqual(self.index.search("torch")["status"],"STALE_INDEX")

    def test_unknown_and_invalid_queries(self):
        self.index.build()
        self.assertEqual(self.index.search("zzyzxxyv")["status"],"NO_VOCABULARY_OVERLAP")
        self.assertEqual(self.index.search("x",False)["status"],"INVALID_LIMIT")
        self.assertEqual(self.index.search("")["status"],"INVALID_QUERY")

    def test_vector_corruption_detected_and_rebuilt(self):
        self.index.build()
        with sqlite3.connect(self.index.path) as db:
            db.execute("UPDATE vectors SET embedding='[]' WHERE ordinal=0")
        self.assertEqual(self.index.search("forecast")["status"],"INVALID_INDEX")
        self.assertEqual(self.index.build()["status"],"REBUILT_CORRUPT_INDEX")
        self.assertEqual(self.index.search("forecast")["status"],"OK")

    def test_allowlist_index_context_and_symlink(self):
        secret=self.root/"PRIVATE_MARKETS.md"
        secret.write_text("forbiddenmarker")
        self.index.build()
        self.assertFalse(self.index.search("forbiddenmarker")["results"])
        for budget in (512,600,4000):
            result=self.index.context("gateway budget",budget=budget)
            self.assertLessEqual(len(compact(result).encode()),budget)
        self.a.unlink()
        self.a.symlink_to(secret)
        result=self.index.build()
        self.assertEqual(result["status"],"INSUFFICIENT_CORPUS")
        self.assertEqual(self.index.search("forbiddenmarker")["status"],"STALE_INDEX")

    def test_evaluation_preflight_and_no_promotion(self):
        self.index.build()
        self.assertEqual(evaluate(self.root,self.index)["status"],"LEXICAL_INDEX_NOT_CURRENT")
        Index(self.root).build()
        result=evaluate(self.root,self.index)
        self.assertEqual(result["routing"],"LEXICAL_PRIMARY_VECTOR_SHADOW_ONLY")
        self.assertEqual(result["lexical"]["queries"],result["vector"]["queries"])
        self.assertEqual(result["scope"],"DESCRIPTIVE_DOCUMENT_SMOKE_NOT_INDEPENDENT")

    def test_no_database_when_not_indexed(self):
        self.assertEqual(self.index.search("forecast")["status"],"NOT_INDEXED")
        self.assertFalse(self.index.path.exists())


if __name__=="__main__":
    unittest.main()

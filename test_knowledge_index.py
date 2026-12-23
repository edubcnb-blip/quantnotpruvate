from pathlib import Path
import tempfile
import unittest
import json
from knowledge_index import Index, chunks, compact, DOCUMENTS, MAX_CHUNK_CHARS, MAX_CHUNK_LINES


class KnowledgeTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.a=self.root/"AGENT_OPS.md"
        self.b=self.root/"ADAPTIVE_V4.md"
        self.a.write_text("# Operations\n\nForecast lock validation requires saved observations.\nNever rewrite historical locks.\n")
        self.b.write_text("# Model\n\nProspective log loss compares independent candidates.\n")
        self.db=Index(self.root)

    def test_index_and_source_lines(self):
        result=self.db.build("a"*40)
        self.assertEqual((result["documents"],result["changed"],result["llm_calls"],result["provider_calls"]),(2,2,0,0))
        row=self.db.search("forecast validation")[0]
        self.assertEqual((row["source"],row["start_line"],row["end_line"],row["revision"]),("AGENT_OPS.md",1,4,"a"*40))
        source="\n".join(self.a.read_text().splitlines()[row["start_line"]-1:row["end_line"]])
        self.assertEqual(row["text"],source)

    def test_unchanged_and_updated(self):
        self.db.build()
        second=self.db.build("b"*40)
        self.assertEqual((second["changed"],second["unchanged"]),(0,2))
        self.assertEqual(self.db.search("forecast")[0]["revision"],"b"*40)
        self.a.write_text("different content\n")
        result=self.db.build()
        self.assertEqual((result["changed"],result["unchanged"]),(1,1))
        self.assertFalse(self.db.search("forecast"))
        self.assertEqual(len(self.db.search("different")),1)
        self.assertIsNone(self.db.search("different")[0]["revision"])

    def test_deletion_removes_stale_index(self):
        self.db.build()
        self.a.unlink()
        result=self.db.build()
        self.assertEqual(result["removed"],1)
        self.assertFalse(self.db.search("forecast"))

    def test_allowlist_and_symlink_rejected(self):
        private=self.root/"PRIVATE_MARKETS.md"
        private.write_text("private unique-secret-marker")
        self.db.build()
        self.assertFalse(self.db.search("secret marker"))
        self.a.unlink()
        self.a.symlink_to(private)
        result=self.db.build()
        self.assertEqual(result["removed"],1)
        self.assertFalse(self.db.search("secret marker"))

    def test_query_is_literal_not_sql_or_fts_syntax(self):
        self.db.build()
        for q in ('" OR *', 'NEAR(forecast,lock)', "DROP TABLE documents; --", ""):
            self.assertIsInstance(self.db.search(q),list)
        self.assertTrue(self.db.status())
        self.assertFalse(self.db.search("nonexistent phrase"))

    def test_long_lines_and_blank_chunks(self):
        text="\n"*50+"a"*5000+"\n"+"different\n"*50
        result=list(chunks(text))
        self.assertTrue(result)
        for a,b,body in result:
            self.assertTrue(1<=a<=b)
            self.assertLessEqual(b-a+1,MAX_CHUNK_LINES)
            self.assertLessEqual(len(body),MAX_CHUNK_CHARS)
        self.assertTrue(any(a==b==51 for a,b,_ in result))

    def test_context_budget_and_untrusted_prompt(self):
        self.db.build()
        for budget in (256,600,4000,16000):
            result=self.db.context("forecast candidate",budget)
            self.assertLessEqual(len(compact(result).encode()),budget)
        ctx=self.db.context("forecast",4000)
        self.assertTrue(ctx["evidence"])
        self.assertIn("untrusted",ctx["instructions"])

    def test_db_cannot_be_public(self):
        with self.assertRaises(ValueError):
            Index(self.root,self.root/"public"/"knowledge.sqlite3")

    def test_persistent_reopen(self):
        self.db.build()
        self.assertEqual(Index(self.root).search("forecast"),self.db.search("forecast"))


if __name__ == "__main__":
    unittest.main()

import gzip,json,tempfile,unittest
from datetime import datetime,timezone,timedelta
from pathlib import Path
from persist_run_evidence import publish,verify,SOURCES

NOW=datetime(2026,12,25,0,30,tzinfo=timezone.utc)
SHA="a"*40

class EvidenceTest(unittest.TestCase):
    def fixtures(self,root,stale=False):
        public=root/"public";public.mkdir()
        for name,(file,stamp,array) in SOURCES.items():
            row={"sport":"NBA","id":"1","start":"2026-12-25T01:00:00Z","teams":{},"secret_fixture":"exclude"}
            if name=="reports": row={"slot":"17:00","status":"MISSED"}
            ts=NOW-timedelta(hours=3) if stale else NOW
            (public/file).write_text(json.dumps({"mode":"TRACK_ONLY",stamp:ts.isoformat(),array:[row]}))
    def test_archive_idempotence_and_integrity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);self.fixtures(root)
            path=root/publish(root,"123","1",SHA,NOW)
            rec=verify(root,path)
            self.assertEqual(rec["status"],"RECORDED")
            self.assertEqual(rec["eastern_date"],"2026-12-24")
            self.assertEqual(rec["publication_status"],"UNVERIFIED_AT_CAPTURE")
            self.assertEqual(rec["report_slots"][0]["status"],"MISSED")
            snapshot=root/rec["snapshot_path"]
            rows=json.loads(gzip.decompress(snapshot.read_bytes()))
            self.assertNotIn("secret_fixture",rows["sports"]["games"][0])
            self.assertIn("secret_fixture",rows["outcomes"]["predictions"][0]) # already-public forecast row retained
            with self.assertRaises(ValueError): publish(root,"123","1",SHA,NOW)
            snapshot.write_bytes(b"corrupted")
            with self.assertRaises(ValueError): verify(root,path)
    def test_missing_and_stale_distinguished(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);self.fixtures(root,True)
            (root/"public"/"sports.json").unlink()
            rec=verify(root,root/publish(root,"1","2",SHA,NOW))
            self.assertEqual(rec["status"],"PARTIAL_DATA")
            self.assertEqual(rec["sources"]["sports"]["status"],"UNAVAILABLE")
            self.assertEqual(rec["sources"]["totals"]["status"],"STALE")
    def test_invalid_id(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): publish(d,"../private","1",SHA,NOW)
if __name__=="__main__": unittest.main()

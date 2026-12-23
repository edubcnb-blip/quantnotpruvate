from datetime import datetime, timezone
import ssl
import unittest
from urllib.error import HTTPError, URLError
from free_feed_probe import probe, targets, MAX_RETRIES, SPORTS, BASE, validate, retryable

# 01:00 EST / 02:00 EDT depending the date. Within user maintenance window.
NIGHT=datetime(2026,12,24,6,0,tzinfo=timezone.utc)
DAY=datetime(2026,12,24,18,0,tzinfo=timezone.utc)

def http(code):
    return HTTPError("https://example.invalid",code,"redacted",{},None)


class FreeFeedTest(unittest.TestCase):
    def test_no_network_plan_or_day(self):
        def no_fetch(_):
            self.fail("network call not allowed")
        for now,live in [(NIGHT,False),(DAY,True)]:
            r=probe(now,live=live,fetch=no_fetch)
            self.assertEqual(r["free_calls"],0)
        self.assertEqual(probe(DAY,live=True,fetch=no_fetch)["status"],"OUTSIDE_MAINTENANCE_WINDOW")

    def test_dst_and_targets_fixed(self):
        for date in [NIGHT,datetime(2026,7,24,5,tzinfo=timezone.utc)]:
            result=targets(date)
            self.assertEqual(set(result),set(SPORTS))
            self.assertTrue(all(url.startswith(BASE) and "/scoreboard?" in url and "apiKey" not in url for url in result.values()))
            self.assertEqual(probe(date,live=True,fetch=lambda _ :{"events":[]})["status"],"OK")

    def test_empty_is_not_outage(self):
        r=probe(NIGHT,live=True,fetch=lambda _ :{"events":[]})
        self.assertEqual((r["connected"],r["free_calls"],r["paid_calls"]),(5,5,0))
        self.assertTrue(all(v["events"]==0 for v in r["feeds"].values()))

    def test_transient_retry_recovered(self):
        calls=[]
        def fetch(url):
            calls.append(url)
            if len(calls)==1:
                raise http(503)
            return {"events":[{"id":"1"}]}
        r=probe(NIGHT,live=True,fetch=fetch,sleeper=lambda _:None)
        self.assertEqual((r["free_calls"],r["retries"],r["connected"]),(6,1,5))
        self.assertEqual(calls[0],calls[1])

    def test_global_retry_cap(self):
        def fetch(_):
            raise TimeoutError("sensitive message")
        r=probe(NIGHT,live=True,fetch=fetch,sleeper=lambda _:None)
        self.assertEqual(r["status"],"BLOCKED")
        self.assertEqual(r["free_calls"],len(SPORTS)+MAX_RETRIES)
        self.assertEqual(r["retries"],MAX_RETRIES)
        self.assertNotIn("sensitive",str(r))

    def test_never_retry_auth_or_quota(self):
        for code in (401,403,404,429):
            def fetch(_):
                raise http(code)
            r=probe(NIGHT,live=True,fetch=fetch,sleeper=lambda _:None)
            self.assertEqual((r["free_calls"],r["retries"]),(5 if code==404 else 1,0))
            if code!=404:
                self.assertEqual(sum(f["status"]=="SKIPPED_PROVIDER_GUARD" for f in r["feeds"].values()),4)
        self.assertFalse(retryable(URLError(ssl.SSLCertVerificationError("certificate failed"))))

    def test_duplicate_or_invalid_rows(self):
        r=validate({"events":[{"id":"1"},{"id":"1"},{"id":True},None]})
        self.assertEqual((r["status"],r["duplicate_event_ids"],r["invalid_event_ids"]),("DEGRADED",1,2))
        self.assertEqual(validate({"wrong":[]})["status"],"INVALID_SCHEMA")

    def test_invalid_payload_not_retried(self):
        r=probe(NIGHT,live=True,fetch=lambda _:{"bad":"schema"},sleeper=lambda _:None)
        self.assertEqual((r["free_calls"],r["retries"],r["status"]),(5,0,"BLOCKED"))


if __name__=="__main__":
    unittest.main()

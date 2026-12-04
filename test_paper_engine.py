import unittest
from paper_engine import PaperLedger

class PaperLedgerTests(unittest.TestCase):
    def setUp(self):
        self.ledger = PaperLedger(":memory:")
        self.addCleanup(self.ledger.db.close)

    def test_initial(self):
        self.assertEqual(self.ledger.summary()["virtual_bankroll"],100)
        self.assertFalse(self.ledger.summary()["real_money"])

    def test_win_and_duplicate_settlement(self):
        self.assertTrue(self.ledger.record("a",2,.6))
        self.assertFalse(self.ledger.record("a",2,.6))
        self.assertEqual(self.ledger.summary()["available"],98)
        self.assertTrue(self.ledger.settle("a","WIN"))
        self.assertFalse(self.ledger.settle("a","WIN"))
        self.assertEqual(self.ledger.summary()["virtual_bankroll"],102)

    def test_loss(self):
        self.assertTrue(self.ledger.record("a",2,.6))
        self.ledger.settle("a","LOSS")
        self.assertEqual(self.ledger.summary()["virtual_bankroll"],98)

    def test_push_and_void(self):
        for ticket,result in [("a","PUSH"),("b","VOID")]:
            self.assertTrue(self.ledger.record(ticket,2,.6))
            self.assertTrue(self.ledger.settle(ticket,result))
        self.assertEqual(self.ledger.summary()["virtual_bankroll"],100)

    def test_exposure(self):
        for ticket in ("a","b","c"):
            self.assertTrue(self.ledger.record(ticket,2,.6))
        self.assertFalse(self.ledger.record("d",2,.6))

    def test_negative_ev(self):
        self.assertFalse(self.ledger.record("a",2,.4))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.ledger.record("a",float("nan"),.6)

if __name__ == "__main__":
    unittest.main()

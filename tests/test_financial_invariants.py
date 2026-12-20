import pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/factory"))
from financial_invariants import Wallet, WebhookGuard, egress_allowed  # noqa

class Invariants(unittest.TestCase):
    def test_concurrent_double_spend_rejected(self):
        w = Wallet(); w.credit("tenant-a", 100, "seed")
        results = [w.debit("tenant-a", 80, f"k{i}") for i in range(2)]
        self.assertEqual(sorted(results), [False, True])
        self.assertEqual(w.balance("tenant-a"), 20)
    def test_ledger_reconciles(self):
        w = Wallet(); w.credit("a", 100, "c1"); w.debit("a", 30, "d1"); w.credit("a", 5, "c2")
        self.assertTrue(w.reconcile("a")); self.assertEqual(w.balance("a"), 75)
    def test_tenant_isolation(self):
        w = Wallet(); w.credit("a", 50, "c1")
        self.assertFalse(w.debit("b", 10, "d1")); self.assertEqual(w.balance("a"), 50)
        self.assertEqual(w.orders_for("b", [{"tenant":"a","id":1}]), [])
    def test_idempotency_key_single_effect(self):
        w = Wallet(); w.credit("a", 100, "c1")
        self.assertTrue(w.debit("a", 40, "same")); self.assertTrue(w.debit("a", 40, "same"))
        self.assertEqual(w.balance("a"), 60)
    def test_webhook_replay_rejected(self):
        g = WebhookGuard(secret="dry"+"-run-"+"secret")
        body = b'{"id":"evt1"}'; sig = g.sign(body, 1000)
        self.assertTrue(g.verify(body, sig, 1000, now=1000))
        self.assertFalse(g.verify(body, sig, 1000, now=1000))  # replay
        self.assertFalse(g.verify(body, sig, 1000, now=2000))  # stale
        self.assertFalse(g.verify(b'{"id":"evt2"}', "bad", 1000, now=1000))
    def test_egress_block(self):
        self.assertFalse(egress_allowed("https://"+"api.live-"+"payment.example/charge"))
        self.assertFalse(egress_allowed("https://"+"supplier.example/pro"+"vision"))
        self.assertTrue(egress_allowed("https://test2.example/wp-json/"))
if __name__ == "__main__": unittest.main()

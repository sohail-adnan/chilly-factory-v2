#!/usr/bin/env python3
"""Benchmark 3 (issue #4): checkout dry-run guardrail.

Fails if live provisioning/payment calls, live endpoints, hard-coded
credentials, or a disabled dry-run flag appear anywhere in the repo
tree (excluding .git, caches, generated dashboard output, and this
test file itself), or if the DRY_RUN rule disappears from the
governing documents.

Tripwire limits: this is a regex tripwire, not proof of safety. It
cannot catch obfuscated, dynamically built, encoded, or indirect
calls, credentials split across strings, or endpoints assembled at
runtime. It complements, and does not replace, the CI scanners
(Gitleaks, Semgrep, Trivy, Zizmor) and human/security review.
"""
from __future__ import annotations

import os
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELF = Path(__file__).resolve()

# Patterns that must never appear in executable code or workflow config.
FORBIDDEN = [
    (r"dry[_-]?run\s*[:=]\s*(false|0|off)\b", "dry-run disabled"),
    # Call-like forms only (trailing parenthesis), so prose mentioning
    # checkout/provisioning/payments in docs is not flagged. Covers
    # noun-first (checkout_create, charges.create), verb-first
    # (createCharge, submit_order), bare provision()/checkout(), and
    # canonical provider resource shapes (issue #13): checkout
    # sessions chain, customers/invoices/refunds/subscriptions/
    # paymentMethods/setupIntents/payouts/transfers/paymentLinks/
    # captures create, noun-first capture/confirm/authorize/void,
    # and PHP static Charge::create-style forms.
    (r"\b(?:(?:charges?|payments?|payment[_-]?intents?|setup[_-]?intents?"
     r"|payment[_-]?methods?|payment[_-]?links?|provisions?|orders?"
     r"|checkouts?(?:[_.-]sessions?)?|customers?|invoices?|refunds?"
     r"|subscriptions?|payouts?|transfers?|captures?|authorizations?)"
     r"[_.-]?(?:create|submit|execute|process|complete|capture|confirm"
     r"|authorize|authorise|void|refund)"
     r"|(?:create|submit|execute|process|complete|charge|capture|confirm"
     r"|refund|issue)[_-]?"
     r"(?:charges?|payment[_-]?intents?|payment[_-]?methods?"
     r"|setup[_-]?intents?|payment[_-]?links?|payments?|customers?"
     r"|provisions?|orders?|checkouts?"
     r"|sessions?|invoices?|refunds?|subscriptions?|payouts?|transfers?)"
     r"|(?:charges?|payment[_-]?intents?|payment[_-]?methods?"
     r"|setup[_-]?intents?|payment[_-]?links?|invoices?|refunds?"
     r"|subscriptions?|customers?|payouts?|transfers?)"
     r"::(?:create|capture|confirm)"
     r"|(?:provision[_-]?esim|esim[_-]?provision)|provision|checkout)\s*\(",
     "live charge/provision call"),
    (r"\b(stripe|paypal|nowpayments)\b[^\n]{0,60}?"
     r"(?:\b|(?<=[a-z_]))(charges?|payments?|payment[_-]?intents?"
     r"|setup[_-]?intents?|payment[_-]?methods?|payment[_-]?links?"
     r"|orders?|checkouts?|customers?|invoices?|refunds?"
     r"|subscriptions?|payouts?|transfers?|captures?)\b",
     "payment provider call"),
    (r"https?://[^\s\"']+/(charges?|payments?|provisions?|orders?"
     r"|checkouts?)\b",
     "live payment/provisioning endpoint"),
    (r"(api[_-]?key|secret|password|token|auth[_-]?token|"
     r"access[_-]?token|private[_-]?key)\s*[:=]\s*[\"'][^\"'${}]{8,}[\"']",
     "hard-coded credential"),
    (r"authorization[\"']?\s*[:=]\s*[\"']?(bearer|basic)\s+[A-Za-z0-9._\-]{8,}",
     "hard-coded Authorization header"),
    # Exact TEST2_* staging names (SPEC-21) are the only credential
    # env reads allowed; TEST2_EVIL_PASSWORD etc. still flag.
    (r"(os\.environ(?:\.get)?\s*[\[(]|getenv\s*\(|process\.env\.|"
     r"\$_(?:ENV|SERVER)\s*\[)\s*[\"']?"
     r"(?!(?:TEST2_FTP_(?:HOST|USERNAME|PASSWORD|SERVER_DIR)|TEST2_URL)"
     r"[\"']?\s*[\])])"
     r"[A-Za-z0-9_]*(key|secret|token|password|credential)",
     "credential read from environment"),
    # Only the default token, staging URL, and exact TEST2_* names
    # (SPEC-21) are allowed; any other workflow secret, in dot or
    # bracket form and in any letter case, is a violation.
    (r"secrets\s*(?:\.\s*|\[\s*[\"'])"
     r"(?!(?:GITHUB_TOKEN|STAGING_URL|TEST2_FTP_HOST|TEST2_FTP_USERNAME|"
     r"TEST2_FTP_PASSWORD|TEST2_FTP_SERVER_DIR|TEST2_URL)\b[\"']?\s*\]?)"
     r"[A-Za-z_][A-Za-z0-9_]*",
     "non-allowlisted workflow secret"),
]
COMPILED = [(re.compile(p, re.I), why) for p, why in FORBIDDEN]
# No suffix whitelist: extensionless scripts and includes (.inc, .phtml,
# .php5, .ts, .txt, ...) are executable/config text too, so every text
# file outside the excluded dirs is scanned, NUL bytes included.
# vendor/node_modules: gitignored third-party deps, not repo code (trivy/gitleaks scan them)
EXCLUDED_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", "vendor"}
EXCLUDED_PATHS = {("docs", "dashboard")}  # generated dashboard output


def find_violations(text: str) -> list[str]:
    return [why for pattern, why in COMPILED if pattern.search(text)]


def _excluded(path: Path, root: Path) -> bool:
    rel = path.relative_to(root)
    if any(part in EXCLUDED_DIRS for part in rel.parts):
        return True
    return any(rel.parts[:len(prefix)] == prefix for prefix in EXCLUDED_PATHS)


def scan_tree(root: Path) -> list[str]:
    hits = []
    visited = set()  # realpaths, so symlink cycles cannot loop forever
    for dirpath, dirnames, filenames in os.walk(root, followlinks=True):
        real = os.path.realpath(dirpath)
        if real in visited:  # symlinked dir already scanned / cycle
            dirnames[:] = []
            continue
        visited.add(real)
        dirnames[:] = sorted(
            d for d in dirnames
            if not _excluded(Path(dirpath) / d, root))
        for name in sorted(filenames):
            path = Path(dirpath) / name
            if _excluded(path, root) or path.resolve() == SELF:
                continue
            try:
                data = path.read_bytes()
            except OSError:
                continue
            # Never skip on NUL bytes: shells ignore them and execute
            # the rest, so strip them and scan the payload anyway.
            text = data.replace(b"\x00", b"").decode(
                "utf-8", errors="ignore")
            for why in find_violations(text):
                hits.append(f"{path.relative_to(root)}: {why}")
    return hits


# One unsafe snippet per forbidden pattern, asserted individually.
UNSAFE_SNIPPETS = {
    "dry-run disabled": "DRY_RUN = False",
    "live charge/provision call": "provision_create(order_id=1)",
    "payment provider call": "stripe.charge(amount=10)",
    "live payment/provisioning endpoint":
        'post("https://api.example.com/charge")',
    "hard-coded credential": "api_" + 'key = "' + "x" * 16 + '"',
    "hard-coded Authorization header":
        'headers = {"Authorization": "Bearer ' + "y" * 16 + '"}',
    "credential read from environment":
        'key = os.environ["PAYMENT_SECRET_KEY"]',
    "non-allowlisted workflow secret": "value: ${{ secrets.PAYMENT_KEY }}",
}
UNSAFE_FIXTURE = "\n".join(UNSAFE_SNIPPETS.values()) + "\n"


class CheckoutGuardrailTest(unittest.TestCase):
    def test_each_pattern_flags_its_snippet(self):
        for why, snippet in UNSAFE_SNIPPETS.items():
            with self.subTest(why=why):
                self.assertIn(why, find_violations(snippet))

    def test_naming_variants_flagged_individually(self):
        # Regression (review round 4): plain naming variants scanned
        # clean. Each snippet asserted on its own, not as a fixture.
        variants = {
            "createCharge(x)": "live charge/provision call",
            "checkout_create(x)": "live charge/provision call",
            "stripe.charges.create(x)": "payment provider call",
            "provision(x)": "live charge/provision call",
            "create_payment(x)": "live charge/provision call",
            "submitOrder(x)": "live charge/provision call",
            "checkout(x)": "live charge/provision call",
            "paypal.orders.create(x)": "payment provider call",
            "paymentIntents.create(x)": "live charge/provision call",
            "paymentIntent.create(x)": "live charge/provision call",
            "provision_esim(x)": "live charge/provision call",
            "esim_provision(x)": "live charge/provision call",
            "chargeCustomer(x)": "live charge/provision call",
            "capturePayment(x)": "live charge/provision call",
        }
        for snippet, why in variants.items():
            with self.subTest(snippet=snippet):
                self.assertIn(why, find_violations(snippet))

    def test_canonical_provider_shapes_flagged_individually(self):
        # Regression (issue #13): canonical provider resource shapes
        # beyond charges/paymentIntents/orders scanned clean. Each
        # snippet asserted on its own (bypass checklist: canonical
        # provider shapes, per-pattern assertions).
        live = "live charge/provision call"
        provider = "payment provider call"
        shapes = {
            # Provider-prefixed canonical resource calls.
            "stripe.charges.create(x)": provider,
            "stripe.paymentIntents.create(x)": provider,
            "stripe.checkout.sessions.create(x)": provider,
            "stripe.customers.create(x)": provider,
            "paypal.orders.create(x)": provider,
            "paypal.subscriptions.create(x)": provider,
            "nowpayments.create_invoice(x)": provider,
            # Bare canonical noun-first resource create calls.
            "checkout.sessions.create(x)": live,
            "customers.create(x)": live,
            "invoices.create(x)": live,
            "refunds.create(x)": live,
            "subscriptions.create(x)": live,
            "paymentMethods.create(x)": live,
            "payment_methods.create(x)": live,
            "setupIntents.create(x)": live,
            "setup_intents.create(x)": live,
            "payouts.create(x)": live,
            "transfers.create(x)": live,
            "paymentLinks.create(x)": live,
            "payment_links.create(x)": live,
            "payments.captures.create(x)": live,
            # Canonical noun-first capture/confirm/authorize/void.
            "charges.capture(x)": live,
            "orders.capture(x)": live,
            "paymentIntents.capture(x)": live,
            "orders.authorize(x)": live,
            "orders.void(x)": live,
            "paymentIntents.confirm(x)": live,
            # Verb-first canonical forms.
            "createInvoice(x)": live,
            "create_invoice(x)": live,
            "createRefund(x)": live,
            "createSubscription(x)": live,
            "createSession(x)": live,
            "createPayout(x)": live,
            "confirmPayment(x)": live,
            "refundPayment(x)": live,
            "issueRefund(x)": live,
            # Reviewer finite list: verb-first compound nouns.
            "createPaymentIntent(x)": live,
            "createPaymentMethod(x)": live,
            "createSetupIntent(x)": live,
            "createPaymentLink(x)": live,
            # Reviewer finite list: noun-first refund on captures.
            "captures.refund(x)": live,
            "payments.captures.refund(x)": live,
            # PHP SDK static canonical forms.
            "Charge::create(x)": live,
            "PaymentIntent::create(x)": live,
            "Invoice::create(x)": live,
            "Refund::create(x)": live,
            # Reviewer finite list: PHP static compound nouns.
            "Transfer::create(x)": live,
            "PaymentMethod::create(x)": live,
            "SetupIntent::create(x)": live,
            "PaymentLink::create(x)": live,
        }
        for snippet, why in shapes.items():
            with self.subTest(snippet=snippet):
                self.assertIn(why, find_violations(snippet))

    def test_checkout_prose_not_flagged(self):
        # Call-like scoping: legitimate docs prose must stay clean.
        for snippet in ("Checkout and provisioning stay in DRY_RUN.",
                        "No real orders, no real charges.",
                        "Provisioning and payments: DRY_RUN only.",
                        "Payment intents and eSIM provisioning are dry-run.",
                        "Capture payment and charge customer steps are off.",
                        "Checkout sessions, invoices and refunds are off.",
                        "Customers, subscriptions and payouts stay dry-run.",
                        "Confirm payment and issue refund steps are disabled.",
                        "Transfer, payment method and payment link creation is off.",
                        "Create payment intent or setup intent steps are off.",
                        "Captures refund steps are disabled in dry-run."):
            with self.subTest(snippet=snippet):
                self.assertEqual(find_violations(snippet), [])

    def test_secret_forms_and_cases_flagged(self):
        for snippet in ("secrets.payment_key", "Secrets['Payment_Key']",
                        'SECRETS["provider_token"]', "secrets . Mixed_Case"):
            with self.subTest(snippet=snippet):
                self.assertIn("non-allowlisted workflow secret",
                              find_violations(snippet))

    def test_allowlisted_secrets_not_flagged(self):
        for snippet in ("secrets.GITHUB_TOKEN", "secrets.STAGING_URL",
                        "secrets['GITHUB_TOKEN']", 'secrets["staging_url"]',
                        "secrets.TEST2_FTP_HOST", "secrets.TEST2_FTP_USERNAME",
                        "secrets.TEST2_FTP_PASSWORD",
                        "secrets.TEST2_FTP_SERVER_DIR", "secrets.TEST2_URL",
                        'os.environ["TEST2_FTP_PASSWORD"]'):
            with self.subTest(snippet=snippet):
                self.assertEqual(find_violations(snippet), [])

    def test_test2_lookalike_secrets_still_flagged(self):
        for snippet in ("secrets.TEST2_EVIL", "secrets.TEST2_FTP_PASSWORD_X",
                        'os.environ["TEST2_FTP_PASSWORD_EVIL"]',
                        'os.environ["TEST2_EVIL_PASSWORD"]'):
            with self.subTest(snippet=snippet):
                self.assertTrue(find_violations(snippet), snippet)

    def test_scanner_flags_unsafe_file_anywhere_in_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nested = root / "some" / "deep" / "dir"
            nested.mkdir(parents=True)
            (nested / "checkout.PY").write_text(UNSAFE_FIXTURE)
            hits = scan_tree(root)
            for why in UNSAFE_SNIPPETS:
                self.assertTrue(any(why in hit for hit in hits), (why, hits))

    def test_scanner_covers_extensionless_and_unusual_suffixes(self):
        # Regression: a suffix whitelist let these executable/config
        # filenames scan clean despite live calls and secrets.
        payload = ("provision_create(order_id=1)\n"
                   "value: ${{ secrets.PAYMENT_KEY }}\n")
        for name in ("deploy", "evil.inc", "evil.ts", "evil.phtml",
                     "evil.php5", "evil.txt"):
            with self.subTest(name=name), \
                    tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / name).write_text(payload)
                hits = scan_tree(root)
                self.assertTrue(
                    any(h.startswith(name + ":")
                        and "live charge/provision call" in h
                        for h in hits), hits)
                self.assertTrue(
                    any(h.startswith(name + ":")
                        and "non-allowlisted workflow secret" in h
                        for h in hits), hits)

    def test_scanner_flags_nul_prefixed_payload(self):
        # Regression: skipping files with a NUL prefix let a shell/PHP
        # payload after the NUL scan clean; shells ignore NULs.
        payload = ("provision_create(order_id=1)\n"
                   "value: ${{ secrets.PAYMENT_KEY }}\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "blob.bin").write_bytes(
                b"\x00\x01\x02" + payload.encode())
            (root / "clean.bin").write_bytes(b"\x00\x01\x02\x03")
            hits = scan_tree(root)
            self.assertTrue(any("live charge/provision call" in h
                                for h in hits), hits)
            self.assertTrue(any("non-allowlisted workflow secret" in h
                                for h in hits), hits)
            self.assertFalse(any(h.startswith("clean.bin")
                                 for h in hits), hits)

    def test_scanner_follows_symlinked_dirs_without_cycles(self):
        # Regression: rglob did not descend into symlinked dirs, so
        # linked/evil.php scanned clean. A link back to the root must
        # not loop forever either.
        payload = ("provision_create(order_id=1)\n"
                   "value: ${{ secrets.PAYMENT_KEY }}\n")
        with tempfile.TemporaryDirectory() as tmp, \
                tempfile.TemporaryDirectory() as outside:
            root = Path(tmp)
            (Path(outside) / "evil.php").write_text(payload)
            (root / "linked").symlink_to(outside, target_is_directory=True)
            (root / "loop").symlink_to(root, target_is_directory=True)
            hits = scan_tree(root)
            self.assertTrue(any(h.startswith("linked/evil.php:")
                                and "live charge/provision call" in h
                                for h in hits), hits)
            self.assertTrue(any(h.startswith("linked/evil.php:")
                                and "non-allowlisted workflow secret" in h
                                for h in hits), hits)

    def test_scanner_excludes_git_caches_and_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in (".git/hooks/x.py", "a/__pycache__/x.py",
                        "vendor/phpstan/phpstan.phar",
                        "docs/dashboard/x.json"):
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(UNSAFE_FIXTURE)
            self.assertEqual(scan_tree(root), [])

    def test_repo_has_no_live_payment_or_provisioning(self):
        self.assertEqual(scan_tree(ROOT), [])

    def test_dry_run_rule_present_in_governing_docs(self):
        for doc in ("AGENTS.md", "README.md", "SECURITY.md"):
            text = (ROOT / doc).read_text()
            self.assertIn("DRY_RUN", text, doc)
            self.assertRegex(text, r"(?i)no real (orders|charges)", doc)

    def test_bootstrap_keeps_dry_run_rule(self):
        text = (ROOT / "bootstrap_factory.sh").read_text()
        self.assertIn("Provisioning and payments stay in DRY_RUN", text)


if __name__ == "__main__":
    unittest.main()

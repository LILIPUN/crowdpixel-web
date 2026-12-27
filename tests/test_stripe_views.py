import json
import sqlite3
import sys
import unittest
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))
from stripe_views import receipt_message, result_page
import stripe_sandbox


class StripeViewsTest(unittest.TestCase):
    def setUp(self):
        self.row = dict(id="test-reference", email="test@example.invalid", plan="CLUB",
                        subtotal=44900, discount=4490, tax=8486, total=48896,
                        state="paid", sandbox=1, data=json.dumps({"language": "es"}))

    def test_return_without_webhook_does_not_confirm_payment(self):
        page = result_page("es")
        self.assertIn("Estamos verificando", page)
        self.assertNotIn("Pago de prueba confirmado", page)
        self.assertNotIn("488,96", page)

    def test_confirmed_receipt_has_final_breakdown_in_spanish(self):
        page = result_page("es", self.row)
        self.assertIn("Pago de prueba confirmado", page)
        for value in ("449,00 €", "44,90 €", "84,86 €", "488,96 €"):
            self.assertIn(value, page)
        self.assertNotIn(self.row["email"], page)
        self.assertNotIn(self.row["id"], page)

    def test_live_receipt_cannot_confirm_sandbox_page(self):
        self.assertNotIn("Pago de prueba confirmado", result_page("es", self.row | {"sandbox": 0}))

    def test_return_lookup_requires_matching_verified_test_receipt(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.row_factory = sqlite3.Row
        db.executescript("""CREATE TABLE bookings(id,checkout,state,plan);
          CREATE TABLE payment_receipts(booking,session,subtotal,discount,tax,total,sandbox);
          INSERT INTO bookings VALUES('booking','cs_test_known','paid','CLUB');""")
        with patch.object(stripe_sandbox.store, "tx", side_effect=lambda: nullcontext(db)):
            self.assertIsNone(stripe_sandbox.payment_result("cs_test_known"))
            db.execute("INSERT INTO payment_receipts VALUES('booking','cs_test_other',44900,4490,8486,48896,1)")
            self.assertIsNone(stripe_sandbox.payment_result("cs_test_known"))
            db.execute("UPDATE payment_receipts SET session='cs_test_known'")
            self.assertEqual(stripe_sandbox.payment_result("cs_test_known")["total"], 48896)
            self.assertIsNone(stripe_sandbox.payment_result("cs_test_unknown"))
            db.execute("UPDATE payment_receipts SET sandbox=0")
            self.assertIsNone(stripe_sandbox.payment_result("cs_test_known"))
            self.assertIsNone(stripe_sandbox.payment_result("cs_live_known"))

    def test_refunded_receipt_does_not_claim_paid(self):
        page = result_page("en", self.row | {"state": "refunded"})
        self.assertIn("has been refunded", page)
        self.assertNotIn("Test payment confirmed", page)

    def test_english_page_and_cancel_return_to_english_landing(self):
        page = result_page("en", cancelled=True)
        self.assertIn('lang="en"', page)
        self.assertIn("You cancelled", page)
        self.assertIn('href="https://crowdpixel.es/lite/en/"', page)
        self.assertNotIn("Test payment confirmed", page)

    def test_paid_receipt_overrides_cancel_query(self):
        self.assertIn("Pago de prueba confirmado", result_page("es", self.row, cancelled=True))

    def test_bilingual_mail_preserves_sender_and_test_label(self):
        for lang, subject, total in (("es", "PRUEBA", "488,96 €"), ("en", "TEST", "€488.96")):
            row = self.row | {"data": json.dumps({"language": lang})}
            msg = receipt_message(row)
            self.assertTrue(str(msg["Subject"]).startswith(subject))
            self.assertEqual(msg["From"], "CrowdPixel <info@dalstonlabs.es>")
            self.assertEqual(msg["Reply-To"], "info@dalstonlabs.es")
            self.assertIn(total, msg.get_body(preferencelist=("plain",)).get_content())
            self.assertIn(f'lang="{lang}"', msg.get_body(preferencelist=("html",)).get_content())

    def test_mail_escapes_customer_content(self):
        msg = receipt_message(self.row | {"id": "<img src=x onerror=alert(1)>"})
        html = msg.get_body(preferencelist=("html",)).get_content()
        self.assertNotIn("<img src=x", html)
        self.assertIn("&lt;img src=x", html)

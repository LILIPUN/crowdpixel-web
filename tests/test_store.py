import os, sys, uuid, types, tempfile, time, json, hmac, unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))
import app, store as s, shows


class StoreTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.enterContext(patch.object(app, "DB_PATH", tmp.name + "/db"))
        self.enterContext(
            patch.dict(
                os.environ,
                dict(
                    STRIPE_SECRET_KEY="sk_test_fake",
                    STRIPE_WEBHOOK_SECRET="secret",
                    STRIPE_TEST_TAX_READY="1",
                    STRIPE_PRODUCT_SALA="prod_test_sala",
                    STRIPE_PRODUCT_CLUB="prod_test_club",
                    STRIPE_PRODUCT_STAGE="prod_test_stage",
                    MAIL_TRANSPORT="smtp",
                    SMTP_HOST="local",
                    SMTP_USER="local",
                    SMTP_PASSWORD="local",
                    MAIL_FROM="test@example.invalid",
                    LITE_GATEWAY="http://localhost",
                    LITE_VIEWER="https://viewer.example.invalid",
                    LITE_BRIDGE_KEY="b" * 32,
                    LITE_ADMIN_KEY="a" * 32,
                    LITE_ACCESS_KEY="x" * 32,
                    EUR_CENTS_SALA="100",
                    EUR_CENTS_CLUB="200",
                    EUR_CENTS_STAGE="300",
                    LITE_REFUND_TEST="1",
                ),
            )
        )
        app.initialize()
        self.out = []
        s.start(app.connection, self.out.append, False)
        self.create = self.enterContext(
            patch.object(
                s.stripe.checkout.Session,
                "create",
                return_value=types.SimpleNamespace(
                    id="cs_demo", url="https://example.invalid"
                ),
            )
        )
        self.key = str(uuid.uuid4())
        self.sid = str(uuid.uuid4())
        self.data = dict(
            id=self.key,
            plan="SALA",
            size=150,
            accepted=True,
            name="Ana",
            company="T",
            type="Empresa",
            email="test@example.invalid",
            address="ES",
            country="ES",
            phone="123",
            taxId="demo",
            venue="Sala",
            city="Madrid",
            zone="Europe/Madrid",
            hour="21:00",
            event="Show",
            amount=100,
            date=(
                datetime.now(ZoneInfo("Europe/Madrid")) - timedelta(hours=6)
            ).strftime("%Y-%m-%d"),
        )
        self.obj = dict(
            object="checkout.session",
            mode="payment",
            payment_status="paid",
            id="cs_demo",
            client_reference_id=self.key,
            payment_intent="pi_demo",
            currency="eur",
            livemode=False,
            status="complete",
            metadata={"booking":self.key,"plan":"SALA"},
            amount_subtotal=100,
            amount_total=121,
            total_details={"amount_discount":0,"amount_tax":21,"amount_shipping":0},
            automatic_tax={"enabled":True,"status":"complete"},
            line_items={"has_more":False,"data":[{"quantity":1,"currency":"eur","amount_subtotal":100,"price":{"product":"prod_test_sala","unit_amount":100,"currency":"eur","tax_behavior":"exclusive"}}]},
        )
        self.retrieve = self.enterContext(patch.object(s.stripe.checkout.Session,"retrieve",return_value=self.obj))

    def hook(self, kind="checkout.session.completed", **kw):
        self.retrieve.return_value = {**self.obj, **kw}
        raw = json.dumps(
            dict(
                id="evt",
                object="event",
                livemode=False,
                type=kind,
                data=dict(object={**self.obj, **kw}),
            )
        ).encode()
        t = str(int(time.time()))
        sig = hmac.digest(b"secret", t.encode() + b"." + raw, "sha256").hex()
        s.webhook(raw, "t=" + t + ",v1=" + sig)

    def row(self):
        with s.tx() as db:
            return s.booking(db, self.key)

    def pay(self):
        s.checkout(self.data)
        self.hook()
        self.code = s.code(self.row())

    def call(self, path, **kw):
        return s.api(path, dict(code=self.code, sid=self.sid) | kw, "local")

    def test_payment_and_duplicate(self):
        s.checkout(self.data)
        with self.assertRaises(ValueError):
            s.webhook(b"{}", "invalid")
        with self.assertRaises(ValueError):
            self.hook(amount_total=1)
        self.hook(payment_status="unpaid")
        self.assertEqual(self.row()["state"], "pending")
        self.hook()
        self.hook()
        s.flush()
        s.flush()
        self.assertEqual(len(self.out), 1)
        self.assertIn(
            s.code(self.row()), self.out[0].get_body(("plain",)).get_content()
        )
        self.assertEqual(self.row()["state"], "paid")

    def test_discount_and_tax_are_recorded(self):
        s.checkout(self.data)
        self.hook(amount_total=109,total_details={"amount_discount":10,"amount_tax":19,"amount_shipping":0})
        with s.tx() as db:
            receipt=db.execute("SELECT subtotal,discount,tax,total FROM payment_receipts WHERE booking=?",(self.key,)).fetchone()
        self.assertEqual(tuple(receipt),(100,10,19,109))
        self.assertEqual(self.row()["state"],"paid")

    def test_live_keys_are_blocked_even_with_old_flag(self):
        with patch.dict(os.environ, STRIPE_SECRET_KEY="sk_live_dummy",LITE_LIVE_CHECKOUT="1"):
            self.assertFalse(s.configured())
            with self.assertRaises(ValueError):s.checkout(self.data)
            with self.assertRaises(ValueError):self.hook()
        self.create.assert_not_called()

    def test_receipt_must_match_product_tax_and_booking(self):
        s.checkout(self.data)
        for change in [
            {"livemode":True}, {"metadata":{"booking":"other","plan":"SALA"}},
            {"amount_subtotal":99}, {"automatic_tax":{"enabled":True,"status":"failed"}},
            {"total_details":{"amount_discount":101,"amount_tax":21,"amount_shipping":0}},
            {"total_details":{"amount_discount":0,"amount_tax":True,"amount_shipping":0}},
            {"line_items":{"has_more":False,"data":[{"quantity":1,"price":{"product":"prod_other"}}]}},
        ]:
            with self.subTest(change=change),self.assertRaises(ValueError):self.hook(**change)
        self.assertEqual(self.row()["state"],"pending")
        with s.tx() as db:self.assertEqual(db.execute("SELECT COUNT(*) FROM payment_receipts").fetchone()[0],0)

    def test_full_discount_can_complete_without_payment_intent(self):
        s.checkout(self.data)
        self.hook(payment_status="no_payment_required",payment_intent=None,amount_total=0,total_details={"amount_discount":100,"amount_tax":0,"amount_shipping":0})
        self.assertEqual(self.row()["state"],"paid")

    def test_trial_activation_requires_verified_payment_and_sends_once(self):
        import trial_activation as activation
        from unittest.mock import MagicMock
        with s.tx() as db:activation.init(db)
        response=MagicMock();response.__enter__.return_value.status=200
        with patch.dict(os.environ,STRIPE_TEST_RECIPIENT=self.data['email']),patch.object(activation,'urlopen',return_value=response),patch.object(activation.mail_transport,'deliver',side_effect=self.out.append):
            s.checkout(self.data)
            activation.process()
            self.assertEqual(self.out,[])
            self.hook()
            activation.process();activation.process()
        self.assertEqual(len(self.out),1)
        msg=self.out[0]
        self.assertEqual(msg['From'],'CrowdPixel <info@dalstonlabs.es>')
        self.assertIn(s.code(self.row()),msg.get_body(('plain',)).get_content())
        self.assertIn('/api/lite/stripe-test/area/',msg.get_body(('plain',)).get_content())
        self.assertIn('crowdpixel-official.png',msg.get_body(('html',)).get_content())
        private_code=s.code(self.row())
        with s.tx() as db:
            self.assertIsNotNone(db.execute('SELECT mailed FROM trial_activations WHERE booking=?',(self.key,)).fetchone()[0])
            self.assertEqual(s.access(db,private_code)['plan'],'SALA')

    def test_refunded_trial_does_not_activate(self):
        import trial_activation as activation
        from unittest.mock import MagicMock
        with s.tx() as db:activation.init(db)
        s.checkout(self.data);self.hook()
        with s.tx() as db:db.execute("UPDATE bookings SET state='refunded'")
        response=MagicMock();response.__enter__.return_value.status=200
        with patch.dict(os.environ,STRIPE_TEST_RECIPIENT=self.data['email']),patch.object(activation,'urlopen',return_value=response),patch.object(activation.mail_transport,'deliver') as send:
            activation.process();send.assert_not_called()
        private_code=s.code(self.row())
        with s.tx() as db:
            with self.assertRaises(ValueError):s.access(db,private_code)

    def test_payment_creation_enables_tax_and_discount_field(self):
        s.checkout(self.data | {"language":"en"})
        args=self.create.call_args.kwargs
        self.assertEqual(args["automatic_tax"],{"enabled":True})
        self.assertTrue(args["allow_promotion_codes"])
        self.assertEqual(args["line_items"][0]["price_data"]["tax_behavior"],"exclusive")
        self.assertEqual(args["locale"],"en")
        self.assertIn("session_id={CHECKOUT_SESSION_ID}&lang=en", args["success_url"])
        self.assertTrue(args["cancel_url"].endswith("&cancel=1&lang=en"))
        self.assertEqual(args["billing_address_collection"],"required")

    def test_payment_only_order_does_not_enable_public_product(self):
        with patch.dict(os.environ,LITE_GATEWAY=""):
            self.assertFalse(s.configured())
            with self.assertRaises(ValueError):s.checkout(self.data)
            s.checkout(self.data,payment_only=True)
        self.create.assert_called_once()

    def test_capacity_dates_price(self):
        for change in [
            dict(size=151),
            dict(accepted=False),
            dict(amount=1),
            dict(date="2000-01-01"),
        ]:
            with self.assertRaises(ValueError):
                s.checkout(self.data | change)
        self.create.assert_not_called()
        start, end = s.window({"date": "2026-03-28", "zone": "Europe/Madrid"})
        self.assertEqual(end - start, 23 * 3600)

    def test_rotate_and_refund(self):
        self.pay()
        url = self.call("login")["url"]
        self.assertNotIn(self.code, url)
        self.assertTrue(self.call("qr")["png"].startswith("iVBOR"))
        s.admin(dict(action="rotate", key="a" * 32, id=self.key))
        with self.assertRaises(ValueError):
            self.call("login")
        self.code = s.code(self.row())
        self.assertEqual(url, self.call("login")["url"])
        self.hook("charge.refunded", refunded=True)
        self.hook()
        with self.assertRaises(ValueError):
            self.call("login")

    def test_rehearsal_and_expiry(self):
        self.data["date"] = "2099-12-01"
        self.pay()
        self.assertEqual(self.call("login")["capacity"], 5)
        with s.tx() as db:
            db.execute("UPDATE bookings SET ends=?", (time.time() - 1,))
        with self.assertRaises(ValueError):
            self.call("control", action="open")

    def fake(self, r, action, color):
        return dict(
            connected=7,
            command=str(uuid.uuid4()) if action in shows.effects else None,
            frames=[],
        )

    def test_queue_and_lease(self):
        self.pay()
        with patch.object(s, "bridge", self.fake):
            self.call("control", action="open")
            with self.assertRaises(ValueError):
                self.call("control", action="open", sid=str(uuid.uuid4()))
            self.call(
                "script",
                cues=[
                    dict(effect=k, color="#ff00cc", duration=1)
                    for k in ["solid", "stars"]
                ],
            )
            self.call("control", action="play")
            for _ in range(2):
                with s.tx() as db:
                    db.execute("UPDATE shows SET due=0")
                shows.tick(self.row())
            self.call("control", action="pulse")
            self.call("control", action="stop")
            runs = self.call("report")["runs"]
            self.assertEqual(len(runs), 2)
            self.assertEqual(
                [x["effect"] for x in runs[1]["cues"]], ["solid", "stars", "blackout"]
            )
            self.assertTrue(all(x["ended"] for x in runs))

    def test_uncertain_failure_no_refund(self):
        self.pay()
        with patch.object(s, "bridge", self.fake):
            self.call("control", action="open")
        with (
            patch.object(s, "bridge", side_effect=TimeoutError()),
            self.assertRaises(TimeoutError),
        ):
            self.call("control", action="pulse")
        report = self.call("report")
        self.assertTrue(report["runs"][0]["alerts"])
        self.assertIsNone(report["refund"])

    def test_motor_failure_one_test_refund(self):
        self.pay()
        with patch.object(s, "bridge", self.fake):
            self.call("control", action="open")
        with (
            patch.object(
                s, "bridge", side_effect=HTTPError("local", 500, "internal", {}, None)
            ),
            self.assertRaises(HTTPError),
        ):
            self.call("control", action="solid")
        with patch.object(
            s.stripe.Refund,
            "create",
            return_value=types.SimpleNamespace(status="succeeded", id="re_fake"),
        ) as refund:
            with patch.dict(os.environ, STRIPE_SECRET_KEY="sk_live_dummy"):
                shows.refund_test()
            refund.assert_not_called()
            shows.refund_test()
            shows.refund_test()
            refund.assert_called_once()
            self.assertEqual(refund.call_args.kwargs["payment_intent"], "pi_demo")
        self.assertEqual(self.call("report")["refund"]["status"], "succeeded")

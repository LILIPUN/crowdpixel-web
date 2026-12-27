"""Stripe sandbox only. Prices are net; Stripe owns discounts and tax calculation."""
import os

import stripe


def test_key():
    key = os.environ.get("STRIPE_SECRET_KEY", "")
    if not key.startswith(("sk_test_", "rk_test_")):
        raise ValueError("Solo se permiten pagos de prueba.")
    return key


def product(plan):
    return os.environ.get("STRIPE_PRODUCT_" + plan, "")


def configured():
    try:
        test_key()
    except ValueError:
        return False
    return bool(
        os.environ.get("STRIPE_WEBHOOK_SECRET")
        and os.environ.get("STRIPE_TEST_TAX_READY") == "1"
        and all(product(p).startswith("prod_") for p in ("SALA", "CLUB", "STAGE"))
    )


def create(row, data, origin, product_id):
    return stripe.checkout.Session.create(
        api_key=test_key(),
        idempotency_key="lite-test-" + row["id"],
        mode="payment",
        customer_email=data["email"],
        customer_creation="always",
        billing_address_collection="required",
        tax_id_collection={"enabled": True},
        automatic_tax={"enabled": True},
        allow_promotion_codes=True,
        locale=data.get("language", "es"),
        client_reference_id=row["id"],
        metadata={"booking": row["id"], "plan": row["plan"]},
        payment_intent_data={"metadata": {"booking": row["id"]}},
        expires_at=int(row["created"]) + 1800,
        line_items=[{
            "quantity": 1,
            "price_data": {
                "currency": "eur", "unit_amount": row["amount"],
                "tax_behavior": "exclusive", "product": product_id,
            },
        }],
        success_url=origin + ("/lite/en/" if data.get("language") == "en" and not origin.endswith("stripe-test") else "/lite/") + "?stripe_test=1&success=1&session_id={CHECKOUT_SESSION_ID}&lang=" + data.get("language", "es"),
        cancel_url=origin + ("/lite/en/" if data.get("language") == "en" and not origin.endswith("stripe-test") else "/lite/") + "?stripe_test=1&plan=" + row["plan"] + "&cancel=1&lang=" + data.get("language", "es"),
    )


def receipt(session_id, row, product_id):
    """Fetch final values from Stripe, never from browser-submitted amounts."""
    session = stripe.checkout.Session.retrieve(
        session_id, api_key=test_key(), expand=["line_items"],
    )
    if not isinstance(session, dict):
        session = session.to_dict()
    details = session.get("total_details") or {}
    lines = session.get("line_items") or {}
    items = lines.get("data") or []
    item = items[0] if len(items) == 1 else {}
    price = item.get("price") or {}
    metadata = session.get("metadata") or {}
    automatic_tax = session.get("automatic_tax") or {}
    amounts = {
        "subtotal": session.get("amount_subtotal"),
        "discount": details.get("amount_discount"),
        "tax": details.get("amount_tax"),
        "total": session.get("amount_total"),
    }
    if not all(type(v) is int and v >= 0 for v in amounts.values()):
        raise ValueError("Desglose de pago incoherente.")
    paid = session.get("payment_status")
    payment = session.get("payment_intent")
    valid_payment = (
        paid == "paid" and isinstance(payment, str) and payment.startswith("pi_")
    ) or (
        paid == "no_payment_required" and amounts["total"] == 0 and not payment
    )
    if not all([
        session.get("id") == session_id == row["checkout"],
        session.get("livemode") is False,
        session.get("object") == "checkout.session",
        session.get("status") == "complete",
        session.get("mode") == "payment",
        session.get("currency") == "eur",
        session.get("client_reference_id") == row["id"],
        metadata.get("booking") == row["id"],
        metadata.get("plan") == row["plan"],
        valid_payment,
        automatic_tax.get("enabled") is True,
        automatic_tax.get("status") == "complete",
        amounts["subtotal"] == row["amount"],
        amounts["discount"] <= amounts["subtotal"],
        details.get("amount_shipping") == 0,
        amounts["total"] == amounts["subtotal"] - amounts["discount"] + amounts["tax"],
        lines.get("has_more") is False,
        len(items) == 1,
        item.get("quantity") == 1,
        item.get("currency") == "eur",
        item.get("amount_subtotal") == row["amount"],
        price.get("currency") == "eur",
        price.get("unit_amount") == row["amount"],
        price.get("product") == product_id,
        price.get("tax_behavior") == "exclusive",
    ]):
        raise ValueError("Pago incoherente.")
    return amounts | {"payment": payment, "session": session_id}

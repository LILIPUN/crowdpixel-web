"""Customer-facing sandbox receipts. Never infer payment from a return URL."""
import json
from email.message import EmailMessage
from html import escape


COPY = {
    "es": {
        "badge": "ENTORNO DE PRUEBAS",
        "subject": "PRUEBA · Pago confirmado · CrowdPixel Lite · ",
        "paid": "Pago de prueba confirmado.",
        "paid_detail": "Stripe ha confirmado tu pago simulado. Te hemos preparado un correo con el desglose de la operación.",
        "pending": "Estamos verificando tu prueba.",
        "pending_detail": "La confirmación de Stripe todavía está pendiente. Puedes actualizar esta página para consultar su estado.",
        "cancelled": "Has cancelado la prueba.",
        "cancelled_detail": "Puedes volver a preparar una compra simulada.",
        "refunded": "Tu prueba se ha reembolsado.",
        "refunded_detail": "La devolución de esta operación simulada está registrada.",
        "notice": "No se ha movido dinero real. Esta prueba no contrata ni activa un evento.",
        "base": "Base sin IVA", "discount": "Descuento", "tax": "IVA",
        "total": "Total simulado", "reference": "Referencia de prueba",
        "back": "Volver a CrowdPixel Lite", "refresh": "Actualizar estado",
        "plan": "Plan", "title": "Prueba de pago · CrowdPixel Lite",
    },
    "en": {
        "badge": "TEST ENVIRONMENT",
        "subject": "TEST · Payment confirmed · CrowdPixel Lite · ",
        "paid": "Test payment confirmed.",
        "paid_detail": "Stripe has confirmed your simulated payment. We have prepared an email with the transaction breakdown.",
        "pending": "We are verifying your test payment.",
        "pending_detail": "Stripe's confirmation is still pending. You can refresh this page to check its status.",
        "cancelled": "You cancelled the test.",
        "cancelled_detail": "You can prepare another simulated purchase.",
        "refunded": "Your test payment has been refunded.",
        "refunded_detail": "The refund for this simulated transaction has been recorded.",
        "notice": "No real money has moved. This test does not book or activate an event.",
        "base": "Price excluding VAT", "discount": "Discount", "tax": "VAT",
        "total": "Simulated total", "reference": "Test reference",
        "back": "Back to CrowdPixel Lite", "refresh": "Refresh status",
        "plan": "Plan", "title": "Test payment · CrowdPixel Lite",
    },
}


def language(value):
    return "en" if value == "en" else "es"


def money(cents, lang):
    value = f"{cents / 100:.2f}"
    return "€" + value if lang == "en" else value.replace(".", ",") + " €"


def totals(row, lang):
    c = COPY[lang]
    return [(c["base"], money(row["subtotal"], lang)),
            (c["discount"], "−" + money(row["discount"], lang)),
            (c["tax"], money(row["tax"], lang)),
            (c["total"], money(row["total"], lang))]


def breakdown(row, lang):
    rows = "".join(
        f'<tr><td style="padding:12px 0;color:#625b70">{escape(k)}</td>'
        f'<td align="right" style="padding:12px 0;font-weight:bold">{escape(v)}</td></tr>'
        for k, v in totals(row, lang)
    )
    return (f'<h2>{COPY[lang]["plan"]} {escape(row["plan"])}</h2>'
            f'<table role="presentation" width="100%" style="border-collapse:collapse">{rows}</table>')


def receipt_message(row):
    lang = language(json.loads(row["data"]).get("language"))
    c = COPY[lang]
    msg = EmailMessage()
    msg["From"] = "CrowdPixel <info@dalstonlabs.es>"
    msg["To"] = row["email"]
    msg["Reply-To"] = "info@dalstonlabs.es"
    msg["Message-ID"] = f"<stripe-sandbox-{row['id']}@dalstonlabs.es>"
    msg["Subject"] = c["subject"] + row["plan"]
    msg.set_content(c["paid"] + "\n\n" + c["notice"] + "\n\n" +
                    c["plan"] + " " + row["plan"] + "\n" +
                    "\n".join(k + ": " + v for k, v in totals(row, lang)) +
                    "\n\n" + c["reference"] + ": " + row["id"] +
                    "\nCrowdPixel Lite · Powered by Dalston Labs\nhola@dalstonlabs.es")
    html = f'''<!doctype html><html lang="{lang}"><body style="margin:0;background:#eeedf3;font-family:Arial,sans-serif"><table role="presentation" width="100%"><tr><td align="center" style="padding:24px 12px"><table role="presentation" width="600" style="max-width:600px;width:100%;background:white;border-radius:20px;overflow:hidden" cellpadding="0" cellspacing="0"><tr><td style="padding:30px"><span style="display:inline-block;font:800 28px/1.15 Arial,Helvetica,sans-serif;letter-spacing:-1.2px;color:#211335;white-space:nowrap">CrowdPixel<span style="color:#7944ff;letter-spacing:1px;margin-left:10px">LITE</span></span><p style="color:#7944ff;font-size:12px;letter-spacing:2px">POWERED BY DALSTON LABS</p></td></tr><tr><td style="background:#211335;color:white;padding:32px"><p style="color:#d4ff39">{c['badge']}</p><h1 style="font-size:32px;margin:12px 0">{c['paid']}</h1><p style="line-height:1.6">{c['notice']}</p></td></tr><tr><td style="padding:30px">{breakdown(row, lang)}<p style="font-size:12px;color:#625b70;line-height:1.7">{c['reference']}: {escape(row['id'])}</p></td></tr><tr><td style="background:#f6f5f9;padding:24px 30px;font-size:13px;color:#625b70">CrowdPixel Lite · Dalston Labs<br>hola@dalstonlabs.es</td></tr></table></td></tr></table></body></html>'''
    msg.add_alternative(html, subtype="html")
    return msg


def result_page(lang, row=None, cancelled=False):
    lang = language(lang)
    c = COPY[lang]
    # Only the locally verified webhook receipt can make this page say "confirmed".
    state = "pending"
    if row and row["state"] == "paid" and row["sandbox"] == 1:
        state = "paid"
    elif row and row["state"] == "refunded":
        state = "refunded"
    elif cancelled:
        state = "cancelled"
    content = breakdown(row, lang) if state == "paid" else ""
    refresh = f'<a class="refresh" href="">{c["refresh"]} ↻</a>' if state == "pending" else ""
    back = "https://crowdpixel.es/lite/" + ("en/" if lang == "en" else "")
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{c['title']}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2eff8;color:#211335;font:17px/1.6 Arial,sans-serif}}main{{max-width:700px;margin:6vh auto;padding:24px}}.brand{{font-weight:800;font-size:23px;letter-spacing:-1px}}.brand b{{color:#7944ff;letter-spacing:1px;margin-left:10px}}.card{{background:white;border-radius:24px;overflow:hidden;margin:26px 0;box-shadow:0 12px 48px #21133512}}header{{background:#211335;color:white;padding:32px}}.badge{{font-size:12px;color:#d4ff39;letter-spacing:2px}}h1{{font-size:clamp(28px,6vw,40px);line-height:1.15;margin:18px 0}}.content{{padding:30px}}.notice{{font-size:14px;color:#625b70}}a{{color:#6330d2;font-weight:700;text-decoration:none}}.refresh{{display:inline-block;background:#d4ff39;color:#211335;padding:12px 20px;border-radius:99px;margin-bottom:20px}}a:focus-visible{{outline:3px solid #7944ff;outline-offset:5px}}footer{{font-size:13px;color:#625b70}}@media(max-width:480px){{main{{padding:16px}}header,.content{{padding:24px}}}}
</style></head><body><main><div class="brand">CrowdPixel<b>LITE</b></div><section class="card"><header><p class="badge">{c['badge']}</p><h1>{c[state]}</h1><p>{c[state + '_detail']}</p></header><div class="content">{content}<p class="notice">{c['notice']}</p>{refresh}<br><a href="{back}">{c['back']} →</a></div></section><footer>Powered by Dalston Labs · hola@dalstonlabs.es</footer></main></body></html>'''

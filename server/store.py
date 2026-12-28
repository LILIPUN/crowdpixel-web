"""One private booking per payment. Times stored as Unix seconds, displayed at venue."""

import base64, hashlib, hmac, html, io, json, logging, os, re, secrets, threading, time, uuid
from contextlib import closing, contextmanager
from datetime import datetime, timedelta
from email.message import EmailMessage
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
import stripe, qrcode
from emails import CATALOG
import shows
import mail_transport
import guard
import stripe_checkout as payments

env = os.environ.get
base = env("LITE_WEB", "https://crowdpixel.es")
plans = ["SALA", "CLUB", "STAGE"]


def capacity(plan):
    return int(CATALOG["plans"][plan]["connections"].replace(".", ""))


def prices():
    return {p: int(env("EUR_CENTS_" + p, "0")) for p in plans}


def configured():
    return (
        all(
            env(k)
            for k in (
                "LITE_GATEWAY",
                "LITE_VIEWER",
                "LITE_BRIDGE_KEY",
                "LITE_ACCESS_KEY",
            )
        )
        and payments.configured()
        and mail_transport.configured()
        and all(0 < n < 100000000 for n in prices().values())
        and min(len(env(k, "")) for k in ["LITE_ACCESS_KEY", "LITE_BRIDGE_KEY"]) >= 32
    )


@contextmanager
def tx():
    with closing(connect()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        yield db


def start(connection, send, background=True):
    global connect, deliver
    connect, deliver = connection, send
    with tx() as db:
        db.executescript("""
  CREATE TABLE IF NOT EXISTS bookings (
   id TEXT PRIMARY KEY, created INTEGER, data TEXT, email TEXT, plan TEXT, amount INTEGER,
   starts INTEGER, ends INTEGER, public TEXT UNIQUE, checkout TEXT UNIQUE, payment TEXT UNIQUE,
   state TEXT DEFAULT 'pending', revision INTEGER DEFAULT 1, controller TEXT, leased INTEGER DEFAULT 0,
   brand TEXT DEFAULT '{}', peak INTEGER DEFAULT 0, launches INTEGER DEFAULT 0, extra INTEGER DEFAULT 0);
  CREATE INDEX IF NOT EXISTS bookings_email ON bookings(email);
  CREATE TABLE IF NOT EXISTS deliveries (booking TEXT, kind TEXT, due INTEGER, attempts INTEGER DEFAULT 0,
   sent INTEGER, PRIMARY KEY(booking,kind));
  CREATE TABLE IF NOT EXISTS codes(digest TEXT PRIMARY KEY,booking TEXT UNIQUE);
  CREATE TABLE IF NOT EXISTS attempts (bucket TEXT PRIMARY KEY, n INTEGER, expires INTEGER);
  CREATE TABLE IF NOT EXISTS payment_quotes (booking TEXT PRIMARY KEY, product TEXT NOT NULL);
  CREATE TABLE IF NOT EXISTS payment_receipts (
   booking TEXT PRIMARY KEY, session TEXT UNIQUE NOT NULL, subtotal INTEGER NOT NULL,
   discount INTEGER NOT NULL, tax INTEGER NOT NULL, total INTEGER NOT NULL,
   currency TEXT NOT NULL DEFAULT 'eur', sandbox INTEGER NOT NULL DEFAULT 1);
  """)
        shows.init(db)
    if background:
        threading.Thread(target=shows.loop, daemon=True).start()
        threading.Thread(target=worker, daemon=True).start()


class PublicError(ValueError):
    """Only explicit validation messages may reach the client."""


def check(test, msg="Revisa los datos de tu solicitud."):
    if not test:
        raise PublicError(msg)


def window(data):
    local = datetime.strptime(data["date"] + " 06:00", "%Y-%m-%d %H:%M").replace(
        tzinfo=ZoneInfo(data["zone"])
    )
    return int(local.timestamp()), int((local + timedelta(days=1)).timestamp())


def validate(d):
    fields = "name email venue city country event date hour zone address taxId company type plan phone".split()
    check(
        all(
            isinstance(d.get(k), str)
            and 0 < len(d[k].strip()) <= 180
            and d[k].isprintable()
            for k in fields
            if k != "company"
        )
    )
    check(
        d["plan"] in plans
        and d["type"] in ["Empresa", "Particular"]
        and d.get("accepted") is True
    )
    check(
        isinstance(d.get("company"), str)
        and len(d["company"]) <= 160 and d["company"].isprintable()
        and (d["type"] == "Particular" or d["company"].strip())
    )
    check(guard.email_ok(d["email"]))
    check(re.fullmatch(r"[+0-9() .#xX-]{3,40}", d["phone"]))
    check(
        type(d.get("size")) is int and 1 <= d["size"] <= capacity(d["plan"]),
        "El aforo supera el límite del plan.",
    )
    datetime.strptime(d["hour"], "%H:%M")
    start, end = window(d)
    check(time.time() < end, "Esa jornada ya ha terminado.")
    check(
        d.get("amount") == prices()[d["plan"]],
        "El precio ha cambiado. Actualiza la página.",
    )
    language = d.get("language", "es")
    check(language in ("es", "en"))
    return {k: d[k].strip() for k in fields} | {"size": d["size"], "language": language}, start, end


def checkout(d, *, payment_only=False):
    # Only an internal operator can request a payment-only sandbox order.
    # The public API always uses configured(), which also requires the event engine.
    check(payments.configured() and mail_transport.configured() if payment_only else configured(), "Contratación temporalmente no disponible.")
    data, start, end = validate(d)
    key = str(uuid.UUID(d["id"]))
    payload = json.dumps(data, sort_keys=True)
    with tx() as db:
        db.execute(
            "INSERT OR IGNORE INTO bookings(id,created,data,email,plan,amount,starts,ends,public) VALUES(?,?,?,?,?,?,?,?,?)",
            (
                key,
                time.time(),
                payload,
                d["email"].lower(),
                d["plan"],
                d["amount"],
                start,
                end,
                secrets.token_hex(16),
            ),
        )
        row = booking(db, key)
        check(
            row["data"] == payload
            and row["amount"] == d["amount"]
            and row["state"] == "pending"
            and time.time() - row["created"] < 1800,
            "Pedido ya tramitado o caducado.",
        )
        db.execute("INSERT OR IGNORE INTO payment_quotes VALUES(?,?)", (key, payments.product(row["plan"])))
        product_id = db.execute("SELECT product FROM payment_quotes WHERE booking=?", (key,)).fetchone()[0]
    session = payments.create(row, data, base, product_id)
    with tx() as db:
        db.execute("UPDATE bookings SET checkout=? WHERE id=?", (session.id, key))
    return {"url": session.url}


def booking(db, key):
    row = db.execute("SELECT * FROM bookings WHERE id=?", (key,)).fetchone()
    check(row, "Pedido no encontrado.")
    return row


def schedule(db, r):
    now = int(time.time())
    db.execute("DELETE FROM deliveries WHERE booking=? AND sent IS NULL", (r["id"],))
    for kind, due in [
        ("Acceso", now),
        ("Personaliza", r["starts"] - 604800),
        ("Ensayo", r["starts"] - 172800),
        ("Hoy", r["starts"]),
        ("Informe", r["ends"] + 3600),
    ]:
        if due >= now:
            db.execute(
                "INSERT OR REPLACE INTO deliveries(booking,kind,due) VALUES(?,?,?)",
                (r["id"], kind, due),
            )


def webhook(raw, sig):
    check(bool(env("STRIPE_WEBHOOK_SECRET")), "Pagos deshabilitados.")
    try:
        event = stripe.Webhook.construct_event(raw, sig, env("STRIPE_WEBHOOK_SECRET")).to_dict()
    except (stripe.SignatureVerificationError, ValueError):
        raise ValueError("Firma incorrecta.")
    payments.test_key()
    check(event.get("livemode") is False, "Solo se permiten eventos de prueba.")
    obj = event["data"]["object"]
    received = None
    if event["type"] in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
        if obj.get("payment_status") not in ("paid", "no_payment_required"):
            return {}
        with tx() as db:
            row = db.execute("SELECT * FROM bookings WHERE id=?", (obj.get("client_reference_id"),)).fetchone()
            if not row:
                return {}
            check(row["checkout"] == obj.get("id"), "Pago incoherente.")
            quote = db.execute("SELECT product FROM payment_quotes WHERE booking=?", (row["id"],)).fetchone()
            check(quote, "Pedido sin configuración fiscal.")
        received = payments.receipt(obj["id"], row, quote[0])
    with tx() as db:
        if event["type"] in ("refund.updated", "refund.failed"):
            db.execute(
                "UPDATE refunds SET status=? WHERE reference=?",
                (obj["status"], obj["id"]),
            )
        elif event["type"] == "charge.refunded" and obj.get("refunded"):
            db.execute(
                "UPDATE bookings SET state='refunded',leased=0 WHERE payment=? OR id=?",
                (obj.get("payment_intent"), obj.get("metadata", {}).get("booking")),
            )
        elif (
            event["type"]
            in (
                "checkout.session.completed",
                "checkout.session.async_payment_succeeded",
            )
            and received is not None
        ):
            key = obj.get("client_reference_id")
            if not db.execute("SELECT 1 FROM bookings WHERE id=?", (key,)).fetchone():
                return {}
            row = booking(db, key)
            if row["state"] == "pending":
                db.execute("INSERT INTO payment_receipts(booking,session,subtotal,discount,tax,total) VALUES(?,?,?,?,?,?)", (key,received["session"],received["subtotal"],received["discount"],received["tax"],received["total"]))
                db.execute(
                    "UPDATE bookings SET state='paid',payment=? WHERE id=?",
                    (received["payment"], key),
                )
                index_code(db, row)
                schedule(db, row)
    return {}


def code(r):
    digest = hmac.digest(
        env("LITE_ACCESS_KEY").encode(),
        (r["id"] + "/" + str(r["revision"])).encode(),
        "sha256",
    )
    s = base64.b32encode(digest).decode()[:16]
    return "CP-" + "-".join(s[i : i + 4] for i in range(0, 16, 4))


def rate(db, key, n, seconds):
    now = time.time()
    db.execute("DELETE FROM attempts WHERE expires<?", (now,))
    db.execute(
        "INSERT INTO attempts VALUES(?,1,?) ON CONFLICT(bucket) DO UPDATE SET n=n+1",
        (key, now + seconds),
    )
    check(
        db.execute("SELECT n FROM attempts WHERE bucket=?", (key,)).fetchone()[0] <= n,
        "Espera unos minutos antes de volver a intentarlo.",
    )


def index_code(db, r):
    db.execute(
        "INSERT OR REPLACE INTO codes VALUES(?,?)",
        (hashlib.sha256(code(r).encode()).hexdigest(), r["id"]),
    )


def access(db, s):
    check(
        isinstance(s, str) and re.fullmatch("CP(-[A-Z2-7]{4}){4}", s),
        "Código no válido.",
    )
    r = db.execute(
        "SELECT b.* FROM bookings b JOIN codes c ON c.booking=b.id WHERE c.digest=? AND b.state='paid' AND b.ends>?",
        (hashlib.sha256(s.encode()).hexdigest(), time.time() - 2592000),
    ).fetchone()
    check(r and hmac.compare_digest(code(r), s), "El código no está activo.")
    return r


def hours(r):
    z = ZoneInfo(json.loads(r["data"])["zone"])
    return (
        " – ".join(
            datetime.fromtimestamp(r[k], z).strftime("%d/%m/%Y %H:%M")
            for k in ("starts", "ends")
        )
        + " · "
        + str(z)
    )


def message(r, kind):
    d = json.loads(r["data"])
    if kind == "Devolución de prueba":
        m = EmailMessage()
        m["To"] = r["email"]
        m["From"] = env("MAIL_FROM")
        m["Subject"] = "CrowdPixel Lite · Simulación de garantía"
        m.set_content(
            "Prueba sin movimiento de dinero. Hemos detectado un error del motor durante "
            + d["event"]
            + " y enviado una solicitud de devolución al entorno de pruebas de Stripe."
        )
        return m
    if kind.startswith("Alerta "):
        m = EmailMessage()
        m["To"] = env("LEAD_NOTIFY_TO", env("MAIL_FROM")).split(",")[0]
        m["From"] = env("MAIL_FROM")
        m["Subject"] = "CrowdPixel Lite · " + kind
        m.set_content(
            "Revisa el informe de " + d["event"] + " en " + base + "/lite/area/?admin"
        )
        return m
    intro = {
        "Acceso": "Tu evento está confirmado. Guarda este código privado.",
        "Personaliza": "Prepara la bienvenida y descarga el QR.",
        "Ensayo": "Prueba el equipo y la conexión antes del evento.",
        "Hoy": "Ya puedes abrir la sala y lanzar tus efectos.",
        "Informe": f"Tu jornada ha terminado. Máximo simultáneo registrado en directo: {r['peak']}. Efectos lanzados: {r['launches']}.",
    }[kind]
    url = base + "/lite/area/"
    text = f"""Hola, {d["name"]}.

{intro}

{d["event"]} · {d["venue"]} · Plan {r["plan"]}
{hours(r)}

{code(r)}

1. Abre el Área cliente e introduce el código.
2. Personaliza la bienvenida y descarga el QR público.
3. Abre la sala para ensayar y comparte solo el QR con tus invitados.
4. Lanza los efectos tantas veces como quieras durante la jornada.

{url}

CrowdPixel · Dalston Labs"""
    m = EmailMessage()
    m["To"] = r["email"]
    m["From"] = "CrowdPixel <" + env("MAIL_FROM") + ">"
    m["Subject"] = "CrowdPixel Lite · " + kind + " · " + d["event"]
    m.set_content(text)
    m.add_alternative(
        '<div style="background:#05060f;color:white;padding:32px;font:16px/1.6 Arial"><b style="color:#00f0ff">CROWDPIXEL / LITE</b><p>'
        + html.escape(text).replace("\n", "<br>")
        + '</p><a style="color:#00f0ff" href="'
        + url
        + '">Acceder a mi evento ↗</a></div>',
        subtype="html",
    )
    return m


def flush():
    with tx() as db:
        job = db.execute(
            "SELECT d.* FROM deliveries d JOIN bookings b ON b.id=d.booking WHERE sent IS NULL AND due<=? AND (b.state='paid' OR kind='Devolución de prueba' OR kind LIKE 'Alerta %') ORDER BY due LIMIT 1",
            (time.time(),),
        ).fetchone()
        if not job:
            return
        r = booking(db, job["booking"])
        args = (r["id"], job["kind"])
        db.execute(
            "UPDATE deliveries SET attempts=attempts+1,due=? WHERE booking=? AND kind=?",
            (time.time() + min(3600, 120 * 2 ** min(6, job["attempts"])), *args),
        )
    msg = message(r, job["kind"])
    tag = hashlib.sha256((r["id"] + "/" + job["kind"] + "/" + str(r["revision"])).encode()).hexdigest()
    msg["Message-ID"] = "<lite-test-" + tag + "@dalstonlabs.es>"
    msg["Reply-To"] = env("SMTP_REPLY_TO", "info@dalstonlabs.es")
    msg.replace_header("Subject", "PRUEBA · " + str(msg["Subject"]))
    note = "PRUEBA: no se ha realizado ningún cobro real. Esta reserva es de prueba.\n\n"
    for part in msg.walk():
        if part.get_content_type() == "text/plain":
            part.set_content(note + part.get_content())
        elif part.get_content_type() == "text/html":
            part.set_content("<p><strong>PRUEBA · Sin cobro real</strong></p>" + part.get_content(),subtype="html")
    deliver(msg)
    with tx() as db:
        db.execute(
            "UPDATE deliveries SET sent=? WHERE booking=? AND kind=?",
            (time.time(), *args),
        )


def worker():
    while True:
        try:
            flush()
            shows.refund_test()
        except Exception as e:
            logging.error("Delivery failed %s", type(e).__name__)
        time.sleep(2)


def audience(r):
    return env("LITE_VIEWER").rstrip("/") + "/?tenant=lite&event=" + r["public"]


def dashboard(r):
    d = json.loads(r["data"])
    now = time.time()
    mode = (
        "Finalizado"
        if now >= r["ends"]
        else "Ensayo"
        if now < r["starts"]
        else "Directo"
    )
    return dict(
        event=d["event"],
        venue=d["venue"],
        plan=r["plan"],
        mode=mode,
        capacity=5 if mode == "Ensayo" else capacity(r["plan"]) + r["extra"],
        hours=hours(r),
        brand=json.loads(r["brand"]),
        peak=r["peak"],
        launches=r["launches"],
        url=audience(r),
    )


def bridge(r, action, color):
    view = dashboard(r)
    check(
        action
        in [
            "open",
            "sync",
            "close",
            "solid",
            "pulse",
            "heart",
            "stars",
            "flash",
            "blackout",
            "strobe",
            "fade",
            "music",
        ]
    )
    check(re.fullmatch("#[a-fA-F0-9]{6}", color))
    until = min(
        r["leased"], r["ends"], r["starts"] if view["mode"] == "Ensayo" else r["ends"]
    )
    request = Request(
        env("LITE_GATEWAY").rstrip("/") + "/internal/lite",
        data=json.dumps(
            dict(
                id=r["public"],
                until=int(1000 * until),
                limit=view["capacity"],
                brand=view["brand"] if action == "open" else None,
                action=action,
                color=color,
            )
        ).encode(),
        headers={
            "Authorization": "Bearer " + env("LITE_BRIDGE_KEY"),
            "Content-Type": "application/json",
        },
    )
    with urlopen(request, timeout=3) as response:
        return json.load(response)


def dispatch(r, d, auto=False):
    sid = str(uuid.UUID(d["sid"]))
    action = d["action"]
    now = time.time()
    with tx() as db:
        r = booking(db, r["id"])
        check(r["state"] == "paid" and now < r["ends"], "Licencia fuera de vigencia.")
        check(
            r["controller"] == sid or r["leased"] <= now,
            "Ya hay otro dispositivo al mando.",
        )
        check(
            action == "open" or (r["controller"] == sid and r["leased"] > now),
            "Vuelve a abrir la sala.",
        )
        db.execute(
            "UPDATE bookings SET controller=?,leased=? WHERE id=?",
            (
                sid,
                0 if action == "close" else r["leased"] if auto else int(now) + 45,
                r["id"],
            ),
        )
        r = booking(db, r["id"])
    stats = bridge(r, action, d.get("color", "#00ffee"))
    n = stats["connected"]
    if r["starts"] <= now and action != "close":
        with tx() as db:
            db.execute(
                "UPDATE bookings SET peak=max(peak,?),launches=launches+? WHERE id=?",
                (n, int(action not in ("open", "sync", "blackout")), r["id"]),
            )
    return dict(**stats, mode=dashboard(r)["mode"], capacity=dashboard(r)["capacity"])


def admin(d):
    check(
        len(env("LITE_ADMIN_KEY", "")) >= 32
        and secrets.compare_digest(env("LITE_ADMIN_KEY"), d.get("key", "")),
        "Acceso denegado.",
    )
    action = d.get("action")
    with tx() as db:
        if action:
            r = booking(db, d["id"])
            check(action == "report" or r["state"] == "paid", "Acción no disponible.")
            if action == "report":
                return shows.reports(db, r["id"])
            if action == "cancel":
                db.execute(
                    "UPDATE bookings SET state='cancelled',leased=0 WHERE id=?",
                    (r["id"],),
                )
            elif action in ("rotate", "send"):
                if action == "rotate":
                    db.execute(
                        "UPDATE bookings SET revision=revision+1,leased=0 WHERE id=?",
                        (r["id"],),
                    )
                index_code(db, booking(db, r["id"]))
                db.execute(
                    "INSERT OR REPLACE INTO deliveries(booking,kind,due) VALUES(?,'Acceso',0)",
                    (r["id"],),
                )
            elif action == "change":
                data = json.loads(r["data"])
                data["date"] = d["date"]
                start, end = window(data)
                check(
                    0 <= d["hours"] <= 24
                    and capacity(r["plan"]) <= d["capacity"] <= 1000
                    and end + 3600 * d["hours"] > time.time()
                )
                db.execute(
                    "UPDATE bookings SET starts=?,ends=?,extra=?,leased=0,data=? WHERE id=?",
                    (
                        start,
                        end + d["hours"] * 3600,
                        d["capacity"] - capacity(r["plan"]),
                        json.dumps(data),
                        r["id"],
                    ),
                )
                schedule(db, booking(db, r["id"]))
            else:
                raise ValueError("Acción no disponible.")
    return listing()


def listing():
    with tx() as db:
        rows = db.execute(
            """SELECT b.*, (SELECT sent FROM deliveries WHERE booking=b.id AND kind='Acceso') AS sent FROM bookings b ORDER BY starts DESC"""
        )
        return {
            "orders": [
                dict(
                    id=r["id"],
                    event=json.loads(r["data"])["event"],
                    date=json.loads(r["data"])["date"],
                    email=r["email"],
                    hours=hours(r),
                    state=r["state"],
                    capacity=capacity(r["plan"]) + r["extra"],
                    active=r["leased"] > time.time(),
                    sent=bool(r["sent"]),
                    payment=r["payment"],
                    peak=r["peak"],
                )
                for r in rows
            ]
        }


def api(path, d, ip):
    if path == "availability":
        return {
            "plans": plans if configured() else [],
            "sandbox": env("STRIPE_SECRET_KEY", "").startswith("sk_test"),
        }
    if path == "plans":
        return {
            "plans": plans if configured() else [],
            "limits": {p: capacity(p) for p in plans},
            "sandbox": env("STRIPE_SECRET_KEY", "").startswith("sk_test"),
        }
    if path in ["checkout", "recover", "login", "admin"]:
        with tx() as db:
            rate(db, path + ip, 30 if path == "admin" else 12, 300)
    if path == "checkout":
        check(d.get("plan") in plans and "amount" not in d)
        return checkout(dict(d, amount=prices()[d["plan"]]))
    if path == "admin":
        return admin(d)
    with tx() as db:
        if path == "recover":
            check(guard.email_ok(d.get("email")))
            email = d["email"].strip().lower()
            rate(db, "recover:" + email, 2, 900)
            db.execute(
                """INSERT OR REPLACE INTO deliveries(booking,kind,due)
     SELECT id,'Acceso',0 FROM bookings WHERE state='paid' AND ends>? AND email=?""",
                (time.time() - 2592000, email),
            )
            return {}
        r = access(db, d.get("code"))
        if path == "login":
            return dashboard(r) | {"cues": shows.script(db, r["id"])}
        if path == "script":
            return shows.save(db, r, d)
        if path == "report":
            return shows.reports(db, r["id"])
        if path == "qr":
            f = io.BytesIO()
            qrcode.make(audience(r)).save(f)
            return {"png": base64.b64encode(f.getvalue()).decode()}
        if path == "save":
            check(
                time.time() < r["ends"] and r["leased"] <= time.time(),
                "Cierra la sala antes de cambiar la bienvenida.",
            )
            brand = {k: d[k] for k in ["logo", "background"] if d.get(k)}
            for src in brand.values():
                check(
                    len(src) < 375000
                    and re.fullmatch(
                        "data:image/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+", src
                    ),
                    "Imagen demasiado grande.",
                )
            db.execute(
                "UPDATE bookings SET brand=? WHERE id=?", (json.dumps(brand), r["id"])
            )
            return {}
    check(path == "control")
    return shows.run_action(r, d)


def handle(h):
    try:
        size = int(h.headers.get("Content-Length", 0))
        check(0 < size <= 1048576)
        body = h.rfile.read(size)
        path = h.path[7:]
        if path == "webhook":
            result = webhook(body, h.headers.get("Stripe-Signature", ""))
        else:
            if h.headers.get("Origin") != "https://crowdpixel.es":
                return h.reply(403, {"error":"Origen incorrecto."})
            check(h.headers.get_content_type() == "application/json")
            check(size <= 16384 or path in ("save", "script"))
            data = json.loads(body)
            check(isinstance(data, dict))
            if path in ("checkout", "recover"):
                guard.verify(connect, data, path)
            result = api(path, data, h.headers.get("X-Real-IP", h.client_address[0]))
        h.reply(200, result)
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        h.reply(
            400,
            {
                "error": str(e)
                if isinstance(e, PublicError)
                else "Revisa los datos."
            },
        )
    except Exception as e:
        logging.error("Store request failed %s", type(e).__name__)
        h.reply(503, {"error": "Servicio no disponible. Vuelve a intentarlo."})

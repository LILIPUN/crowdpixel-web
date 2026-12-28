"""Isolated sandbox webhook receiver. No public checkout, console, or live payments.

Run with its own database and a test-only Stripe key. Marketing is a separate service.
"""
import json
import hashlib
import secrets
from pathlib import Path
from http.cookies import SimpleCookie
import os
import threading
import time
from urllib.parse import parse_qs, urlsplit, urlencode
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import app
import guard
import mail_transport
import store
from stripe_checkout import test_key
from stripe_views import receipt_message, result_page
import trial_activation
import shows

WEBHOOK_PATH = "/api/lite/stripe-test/webhook"


def payment_result(session):
    if not session.startswith("cs_test_") or len(session) > 200:
        return None
    with store.tx() as db:
        return db.execute("""SELECT b.state,b.plan,r.subtotal,r.discount,r.tax,r.total,r.sandbox
         FROM bookings b JOIN payment_receipts r ON r.booking=b.id
         WHERE b.checkout=? AND r.session=b.checkout AND r.sandbox=1""", (session,)).fetchone()


def send_pending():
    with store.tx() as db:
        row = db.execute("""SELECT b.id,b.email,b.plan,b.data,r.subtotal,r.discount,r.tax,r.total
         FROM deliveries d JOIN bookings b ON b.id=d.booking JOIN payment_receipts r ON r.booking=b.id
         WHERE d.kind='Acceso' AND d.sent IS NULL AND d.due<=? AND b.state='paid' LIMIT 1""", (time.time(),)).fetchone()
        if not row:
            return
        # Test mail is delivered only to the owner's explicitly configured mailbox.
        if row["email"].lower() != os.environ["STRIPE_TEST_RECIPIENT"].lower():
            raise ValueError("Unexpected sandbox recipient")
        db.execute("UPDATE deliveries SET attempts=attempts+1,due=? WHERE booking=? AND kind='Acceso'", (time.time()+120,row["id"]))
    mail_transport.deliver(receipt_message(row))
    with store.tx() as db:
        db.execute("UPDATE deliveries SET sent=? WHERE booking=? AND kind='Acceso'", (time.time(),row["id"]))


def worker():
    while True:
        try:
            if os.environ.get("LITE_TRIAL_ACTIVATION") == "1":
                trial_activation.process()
            else:
                send_pending()
        except Exception as exc:
            print("Sandbox receipt retry: " + type(exc).__name__, flush=True)
        time.sleep(2)


class Handler(BaseHTTPRequestHandler):
    def version_string(self):
        return "web"

    def end_headers(self):
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self' https://challenges.cloudflare.com; frame-src https://challenges.cloudflare.com; style-src 'self'; style-src-attr 'unsafe-inline'; font-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        super().end_headers()

    def log_message(self, *_):
        pass

    def respond(self, status, data, cookie=None):
        body=json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        if cookie:self.send_header("Set-Cookie",cookie)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Robots-Tag","noindex, nofollow")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            return self.respond(200,{"ok":True,"mode":"test","livePayments":False})
        location = urlsplit(self.path)
        if os.environ.get("LITE_TRIAL_ACTIVATION") == "1" and location.path.startswith("/api/lite/stripe-test/area/"):
            name=location.path.removeprefix("/api/lite/stripe-test/area/") or "index.html"
            if name not in ("index.html","area.js","area.css"):
                return self.respond(404,{"error":"Not found"})
            path=Path(__file__).parent.parent/"trial-area"/name
            body=path.read_bytes()
            if name=="index.html":
                body=body.replace(b'<html lang="es">',b'<html lang="es" data-api-base="/api/lite/stripe-test/store/">').replace(b'../assets/fonts.css',b'/lite/assets/fonts.css').replace(b'../lite-brand.css',b'/lite/lite-brand.css').replace('ÁREA CLIENTE'.encode(),'ÁREA CLIENTE · PRUEBAS'.encode())
            self.send_response(200)
            self.send_header("Content-Type",{"index.html":"text/html; charset=utf-8","area.js":"text/javascript; charset=utf-8","area.css":"text/css; charset=utf-8"}[name])
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("X-Robots-Tag","noindex, nofollow")
            self.end_headers();self.wfile.write(body);return
        if location.path == "/api/lite/stripe-test/result":
            query = parse_qs(location.query)
            row = payment_result(query.get("session_id", [""])[0])
            return self.respond(200, {k: row[k] for k in ("state","plan","sandbox")} if row else {"state": "pending"})
        if location.path in ("/api/lite/stripe-test/lite/area/", "/api/lite/stripe-test/lite/"):
            query = parse_qs(location.query)
            target = "/lite/en/" if query.get("lang") == ["en"] else "/lite/"
            params = {"stripe_test": "1"}
            for key in ("session_id", "cancel"):
                if key in query:
                    params[key] = query[key][0]
            self.send_response(303)
            self.send_header("Location", target + "?" + urlencode(params))
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Robots-Tag","noindex, nofollow")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        self.respond(404,{"error":"Not found"})

    def do_POST(self):
        if self.path.startswith("/api/lite/stripe-test/store/"):
            return self.trial_api()
        if self.path != WEBHOOK_PATH:
            return self.respond(404,{"error":"Not found"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0 < length <= 1048576:
                return self.respond(413,{"error":"Invalid payload size"})
            store.webhook(self.rfile.read(length),self.headers.get("Stripe-Signature",""))
            self.respond(200,{"received":True})
        except (ValueError,TypeError,KeyError):
            self.respond(400,{"error":"Invalid test event"})
        except Exception as exc:
            print("Sandbox webhook retry: " + type(exc).__name__,flush=True)
            self.respond(503,{"error":"Retry later"})

    def trial_api(self):
        if os.environ.get("LITE_TRIAL_ACTIVATION")!="1":
            return self.respond(404,{"error":"Not found"})
        try:
            if self.headers.get("Origin")!="https://crowdpixel.es" or self.headers.get_content_type()!="application/json":
                return self.respond(403,{"error":"Origen no permitido."})
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=1048576:
                return self.respond(413,{"error":"Solicitud demasiado grande."})
            data=json.loads(self.rfile.read(length));store.check(isinstance(data,dict))
            path=self.path.removeprefix("/api/lite/stripe-test/store/")
            if path=="ticket" and data=={}:
                with store.tx() as db:
                    store.rate(db, "trial-ticket:" + self.client_address[0], 60, 60)
                return self.respond(200,guard.issue(app.connection))
            if path in ("checkout","recover"):
                guard.verify(app.connection,data,path)
            store.check(path in ("plans","checkout","login","recover","script","report","qr","save","control"),"Operación no disponible.")
            cookie=None
            if path=="checkout":
                cookies=SimpleCookie(self.headers.get("Cookie",""))
                token=cookies.get("cp_lite_trial")
                digest=hashlib.sha256((token.value if token else "").encode()).hexdigest()
                with store.tx() as db:
                    allowed=db.execute("SELECT 1 FROM trial_sessions WHERE digest=? AND expires>?",(digest,time.time())).fetchone()
                store.check(allowed,"Accede primero con tu código privado de pruebas.")
                store.check(str(data.get("email","")).lower()==os.environ['STRIPE_TEST_RECIPIENT'].lower(),"Las compras de prueba están limitadas al buzón autorizado.")
            if path=="recover":
                with store.tx() as db:
                    store.rate(db,'trial-recover:'+self.client_address[0],4,900)
                    store.check(guard.email_ok(data.get('email')))
                    address=str(data.get('email','')).strip().lower()
                    store.rate(db,'trial-recover-mail:'+address,2,900)
                    if address==os.environ['STRIPE_TEST_RECIPIENT'].lower():
                        db.execute("UPDATE trial_activations SET mailed=NULL,due=0,generation=generation+1 WHERE booking IN (SELECT id FROM bookings WHERE lower(email)=? AND state='paid' AND ends>?)",(address,time.time()))
                return self.respond(200,{})
            result=store.api(path,data,self.client_address[0])
            if path=="login":
                token=secrets.token_urlsafe(32)
                with store.tx() as db:
                    db.execute("DELETE FROM trial_sessions WHERE expires<?",(time.time(),))
                    db.execute("INSERT INTO trial_sessions VALUES(?,?)",(hashlib.sha256(token.encode()).hexdigest(),time.time()+7200))
                cookie="cp_lite_trial="+token+"; Path=/api/lite/stripe-test/; Max-Age=7200; Secure; HttpOnly; SameSite=Lax"
            self.respond(200,result,cookie)
        except (ValueError,TypeError,KeyError) as exc:
            self.respond(400,{"error":str(exc) if isinstance(exc,store.PublicError) else "Revisa los datos de la prueba."})
        except Exception as exc:
            print("Sandbox area failure: "+type(exc).__name__,flush=True)
            self.respond(503,{"error":"El entorno de pruebas no está disponible. Vuelve a intentarlo."})


if __name__ == "__main__":
    test_key()
    if not os.environ.get("STRIPE_WEBHOOK_SECRET"):
        raise SystemExit("Missing sandbox signing secret")
    app.initialize()
    store.start(app.connection,mail_transport.deliver,background=False)
    with store.tx() as db:trial_activation.init(db)
    if os.environ.get("LITE_TRIAL_ACTIVATION")=="1":
        threading.Thread(target=shows.loop,daemon=True).start()
    threading.Thread(target=worker,daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",8080),Handler).serve_forever()

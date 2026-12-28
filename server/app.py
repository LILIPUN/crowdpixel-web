"""Private same-origin lead endpoint, durable outbox and SMTP delivery worker."""
import json
import logging
import os
import re
import smtplib
import sqlite3
import ssl
import threading
import time
import uuid
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from emails import CATALOG, customer_email, internal_email
import mail_transport
import guard
from contextlib import closing

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
DB_PATH = os.environ.get('LEADS_DB', '/var/lib/crowdpixel-lite/leads.sqlite3')
ORIGINS = {'https://crowdpixel.es'}
stop = threading.Event()


def connection():
    db = sqlite3.connect(DB_PATH, timeout=15)
    db.row_factory = sqlite3.Row
    return db


def initialize():
    os.umask(0o077)
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with closing(connection()) as db, db:
        db.executescript('''PRAGMA journal_mode=WAL;
        CREATE TABLE IF NOT EXISTS tickets(id TEXT PRIMARY KEY, created REAL NOT NULL);
        CREATE TABLE IF NOT EXISTS leads (id TEXT PRIMARY KEY, created REAL NOT NULL, email TEXT NOT NULL, payload TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS lead_email_date ON leads(email,created);
        CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, lead_id TEXT NOT NULL, audience TEXT NOT NULL,
        recipient TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, next_attempt REAL NOT NULL DEFAULT 0,
        sent REAL, UNIQUE(lead_id,audience,recipient));''')
    os.chmod(DB_PATH, 0o600)


def recipients():
    return [v.strip() for v in os.environ.get('LEAD_NOTIFY_TO', '').split(',') if v.strip()]


def ready():
    return bool(mail_transport.configured() and recipients() and os.path.isfile(os.environ.get('LITE_PRICING_FILE','/var/lib/crowdpixel-lite/pricing.json')))


def validate(data):
    if not isinstance(data, dict):
        raise ValueError('Solicitud no válida.')
    kind = data.get('kind')
    if kind not in ['tariff','demo','contact','produced']:
        raise ValueError('Solicitud no válida.')
    limits = {'email':254,'companyType':160,'nombre':120,'empresa':160,'telefono':40,'mensaje':2000,'addon':160}
    language = data.get('language', 'es')
    if language not in ['es', 'en']:
        raise ValueError('Idioma no válido.')
    clean = {'kind':kind, 'language':language}
    for key, limit in limits.items():
        value = data.get(key, '')
        if not isinstance(value, str) or len(value) > limit or any(not c.isprintable() and not (key == 'mensaje' and c in '\n\t') for c in value):
            raise ValueError('Revisa los campos del formulario.')
        clean[key] = value.strip()
    clean['email'] = clean['email'].lower()
    if clean['telefono'] and not re.fullmatch(r'[+0-9() .#xX-]{3,40}', clean['telefono']):
        raise ValueError
    if not guard.email_ok(clean['email']):
        raise ValueError('Introduce un email válido.')
    clean['plan'] = 'DEMO' if kind == 'demo' else 'PRODUCIDO' if kind == 'produced' else data.get('plan','SALA')
    if not isinstance(clean['plan'],str) or clean['plan'] not in CATALOG['plans']:
        raise ValueError('Selecciona un plan válido.')
    if kind == 'contact' and (not clean['nombre'] or not clean['mensaje']):
        raise ValueError('Completa tu nombre y mensaje.')
    if data.get('privacyAccepted') is not True:
        raise ValueError('Debes aceptar la información de privacidad para continuar.')
    clean['privacyVersion'] = '2026-12-27'
    return clean


def enqueue(lead, request_id):
    now = time.time()
    with closing(connection()) as db, db:
        db.execute('BEGIN IMMEDIATE')
        existing = db.execute('SELECT email FROM leads WHERE id=?',(request_id,)).fetchone()
        if existing:
            if existing['email'] != lead['email']:
                raise ValueError('Identificador de solicitud no válido.')
            return request_id
        count = db.execute('SELECT count(*) FROM leads WHERE email=? AND created>?',(lead['email'], now-86400)).fetchone()[0]
        total = db.execute('SELECT count(*) FROM leads WHERE created>?',(now-3600,)).fetchone()[0]
        if count >= 3 or total >= 150:
            raise OverflowError('Ya hemos recibido tu solicitud. Para cualquier detalle, escribe a info@dalstonlabs.es.')
        # Avoid double submissions from a new tab / lost response.
        duplicate = db.execute('SELECT id FROM leads WHERE email=? AND payload=? AND created>?', (lead['email'],json.dumps(lead,ensure_ascii=False),now-600)).fetchone()
        if duplicate:
            return duplicate['id']
        db.execute('INSERT INTO leads VALUES (?,?,?,?)',(request_id,now,lead['email'],json.dumps(lead,ensure_ascii=False)))
        db.execute('INSERT INTO outbox(lead_id,audience,recipient) VALUES (?,?,?)',(request_id,'customer',lead['email']))
        for recipient in dict.fromkeys(recipients()):
            db.execute('INSERT INTO outbox(lead_id,audience,recipient) VALUES (?,?,?)',(request_id,'internal',recipient))
    return request_id


def send_email(job, lead):
    subject, text, html = customer_email(lead) if job['audience'] == 'customer' else internal_email(lead)
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = 'CrowdPixel · Dalston Labs <' + os.environ['MAIL_FROM'] + '>'
    msg['To'] = job['recipient']
    msg['Reply-To'] = os.environ.get('SMTP_REPLY_TO', 'info@dalstonlabs.es') if job['audience']=='customer' else lead['email']
    msg['Message-ID'] = f"<lite-{job['lead_id']}-{job['id']}@dalstonlabs.es>"
    msg.set_content(text)
    msg.add_alternative(html, subtype='html')
    deliver(msg)


def deliver(msg):
    return mail_transport.deliver(msg)



def worker():
    last_cleanup = 0
    while not stop.wait(2):
        if not ready():
            continue
        try:
            with closing(connection()) as db, db:
                job = db.execute('SELECT outbox.*,leads.payload FROM outbox JOIN leads ON leads.id=outbox.lead_id WHERE sent IS NULL AND attempts<8 AND next_attempt<=? ORDER BY outbox.id LIMIT 1',(time.time(),)).fetchone()
            if job:
                try:
                    send_email(job,json.loads(job['payload']))
                    with closing(connection()) as db, db:
                        db.execute('UPDATE outbox SET sent=? WHERE id=?',(time.time(),job['id']))
                    logging.info('Mail delivered job=%s audience=%s',job['id'],job['audience'])
                except Exception as exc:
                    with closing(connection()) as db, db:
                        db.execute('UPDATE outbox SET attempts=attempts+1,next_attempt=? WHERE id=?',(time.time()+min(3600,30*2**job['attempts']),job['id']))
                    # No credentials or personal data in logs, including provider error text.
                    logging.error('Mail delivery failed job=%s type=%s',job['id'],type(exc).__name__)
            if time.time()-last_cleanup>3600:
                with closing(connection()) as db, db:
                    db.execute('DELETE FROM outbox WHERE lead_id IN (SELECT id FROM leads WHERE created<?)',(time.time()-30*86400,))
                    db.execute('DELETE FROM leads WHERE created<?',(time.time()-30*86400,))
                last_cleanup=time.time()
        except Exception as exc:
            logging.error('Outbox worker error type=%s',type(exc).__name__)


class Handler(BaseHTTPRequestHandler):
    server_version = 'CrowdPixel'
    def log_message(self, *_):
        pass

    def reply(self,status,data):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Length',str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/health':
            return self.reply(200,{'ok':True})
        self.reply(404,{'error':'No encontrado.'})

    def do_POST(self):
        if self.path not in ('/leads','/ticket'):
            return self.reply(404,{'error':'No encontrado.'})
        if self.headers.get('Origin') not in ORIGINS:
            return self.reply(403,{'error':'Origen no autorizado.'})
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':
            return self.reply(415,{'error':'Formato no válido.'})
        try:
            length=int(self.headers.get('Content-Length','0'))
            if length<1 or length>16384:
                return self.reply(413,{'error':'Solicitud demasiado grande.'})
            data=json.loads(self.rfile.read(length))
            if self.path == '/ticket':
                if data != {}:
                    raise ValueError
                return self.reply(200,guard.issue(connection))
            if isinstance(data,dict) and data.get('website'):
                return self.reply(202,{'accepted':True,'delivery':'queued'})
            lead=validate(data)
            guard.verify(connection,data,'leads')
            request_id=str(uuid.UUID(str(data.get('requestId',''))))
            if not ready():
                return self.reply(503,{'error':'El envío no está disponible en este momento. Escríbenos a info@dalstonlabs.es.'})
            reference=enqueue(lead,request_id)
            self.reply(202,{'accepted':True,'delivery':'queued','reference':reference})
        except OverflowError as exc:
            self.reply(429,{'error':'Espera antes de volver a intentarlo.'})
        except (ValueError,TypeError):
            self.reply(400,{'error':'Revisa el email y los campos obligatorios del formulario.'})
        except Exception as exc:
            logging.error('Lead endpoint failed type=%s',type(exc).__name__)
            self.reply(503,{'error':'No hemos podido guardar tu solicitud. Escríbenos a info@dalstonlabs.es.'})


if __name__=='__main__':
    initialize()
    threading.Thread(target=worker,daemon=True).start()
    server=ThreadingHTTPServer(('127.0.0.1',8080),Handler)
    server.serve_forever()

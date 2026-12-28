"""One-use form tickets persisted across workers. No personal data in tickets."""
import json
import os
import re
import secrets
import time
from contextlib import closing
from urllib.parse import urlencode
from urllib.request import urlopen


def email_ok(value):
    if not isinstance(value, str) or len(value) > 254 or value.count('@') != 1:
        return False
    local, domain = value.split('@')
    return (0 < len(local) <= 64 and not local.startswith('.') and not local.endswith('.')
            and '..' not in local and re.fullmatch(r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+", local)
            and re.fullmatch(r'(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}', domain))


def keys():
    site, secret = os.getenv('TURNSTILE_SITE_KEY'), os.getenv('TURNSTILE_SECRET_KEY')
    if os.getenv("TURNSTILE_FILE"):
        with open(os.environ["TURNSTILE_FILE"], encoding="ascii") as f:
            config = dict(line.strip().split("=", 1) for line in f if line.strip())
        site = config["TURNSTILE_SITE_KEY"]
        secret = config["TURNSTILE_SECRET_KEY"]
        if not site or not secret:
            raise RuntimeError("Missing Turnstile credential")
    if bool(site) != bool(secret):
        raise RuntimeError('Incomplete Turnstile configuration')
    return site, secret


def issue(connect):
    site, _ = keys()
    ticket = secrets.token_urlsafe(32)
    now = time.time()
    with closing(connect()) as db, db:
        db.execute('DELETE FROM tickets WHERE created < ?', (now - 1800,))
        if db.execute('SELECT count(*) FROM tickets').fetchone()[0] >= 50000:
            raise OverflowError
        db.execute('INSERT INTO tickets VALUES (?,?)', (ticket, now))
    return {'ticket': ticket, 'site': site}


def verify(connect, data, action):
    ticket = data.get('ticket')
    if not isinstance(ticket, str) or len(ticket) != 43 or data.get('website', '') != '':
        raise ValueError
    now = time.time()
    with closing(connect()) as db, db:
        used = db.execute('DELETE FROM tickets WHERE id=? AND created BETWEEN ? AND ?',
                          (ticket, now - 1800, now - 2)).rowcount
    if used != 1:
        raise ValueError
    _, secret = keys()
    if secret:
        token = data.get('token')
        if not isinstance(token, str) or not 1 <= len(token) <= 2048:
            raise ValueError
        payload = urlencode({'secret': secret, 'response': token}).encode()
        with urlopen('https://challenges.cloudflare.com/turnstile/v0/siteverify',
                     data=payload, timeout=5) as response:
            result = json.load(response)
        if (result.get('success') is not True or result.get('hostname') != 'crowdpixel.es'
                or result.get('action') != action):
            raise ValueError

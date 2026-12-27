"""Server-only mail transports. Provider credentials never enter the web bundle."""
import json
import os
import smtplib
import ssl
import urllib.request
from email.utils import getaddresses


def configured():
    if os.environ.get('MAIL_TRANSPORT','smtp')=='resend':
        return bool(os.environ.get('RESEND_API_KEY') and os.environ.get('MAIL_FROM')=='info@dalstonlabs.es' and os.environ.get('RESEND_DOMAIN_VERIFIED')=='1')
    return all(os.environ.get(k) for k in ['SMTP_HOST','SMTP_USER','SMTP_PASSWORD','MAIL_FROM'])


def deliver(msg):
    if os.environ.get('MAIL_TRANSPORT','smtp')=='resend':
        if not configured():raise RuntimeError('Verified mail sender is not configured')
        plain=msg.get_body(preferencelist=('plain',))
        html=msg.get_body(preferencelist=('html',))
        payload={
            'from':str(msg['From']),
            'to':[address for _,address in getaddresses(msg.get_all('To',[]))],
            'subject':str(msg['Subject']),
            'text':plain.get_content() if plain else '',
            'html':html.get_content() if html else '',
            'reply_to':str(msg.get('Reply-To','info@dalstonlabs.es')),
            'headers':{'Message-ID':str(msg['Message-ID'])},
        }
        if getaddresses([payload['from']])[0][1]!='info@dalstonlabs.es':raise RuntimeError('Unexpected public sender')
        request=urllib.request.Request('https://api.resend.com/emails',method='POST',data=json.dumps(payload).encode(),headers={
            'Authorization':'Bearer '+os.environ['RESEND_API_KEY'],
            'Content-Type':'application/json','User-Agent':'CrowdPixel-Lite/1.0',
            'Idempotency-Key':'crowdpixel/'+str(msg['Message-ID']).strip('<>'),
        })
        with urllib.request.urlopen(request,timeout=30) as response:
            if not json.load(response).get('id'):raise RuntimeError('Missing provider acceptance identifier')
        return
    port=int(os.environ.get('SMTP_PORT','465'));context=ssl.create_default_context()
    smtp=smtplib.SMTP_SSL(os.environ['SMTP_HOST'],port,timeout=30,context=context) if port==465 else smtplib.SMTP(os.environ['SMTP_HOST'],port,timeout=30)
    with smtp:
        if port!=465:smtp.ehlo();smtp.starttls(context=context);smtp.ehlo()
        smtp.login(os.environ['SMTP_USER'],os.environ['SMTP_PASSWORD'])
        if smtp.send_message(msg):raise RuntimeError('SMTP rejected recipient')

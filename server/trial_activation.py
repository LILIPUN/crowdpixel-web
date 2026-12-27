"""Durable, owner-only plan activation for verified Stripe sandbox receipts."""
import json
import os
import time
from email.message import EmailMessage
from html import escape
from urllib.request import urlopen

import store
import mail_transport
from email_design import document, button
from stripe_views import COPY, language, totals, breakdown

AREA = 'https://crowdpixel.es/api/lite/stripe-test/area/'


def init(db):
    db.executescript('''CREATE TABLE IF NOT EXISTS trial_activations(
      booking TEXT PRIMARY KEY,created REAL NOT NULL,mailed REAL,attempts INTEGER DEFAULT 0,
      due REAL DEFAULT 0,generation INTEGER DEFAULT 0);
      CREATE TABLE IF NOT EXISTS trial_sessions(digest TEXT PRIMARY KEY,expires REAL NOT NULL);''')


def activation_message(row, code):
    data=json.loads(row['data']);lang=language(data.get('language'));en=lang=='en';c=COPY[lang]
    title=('Your '+row['plan']+' test plan is active.') if en else ('Tu Plan '+row['plan']+' de prueba está activo.')
    intro=('Your simulated payment has been verified. Use the private code below to access your event and rehearse with up to 5 phones before your event day.' if en else 'El pago simulado está verificado. Con este código privado puedes entrar a tu evento y ensayar con hasta 5 móviles antes de la jornada contratada.')
    code_label='YOUR PRIVATE ACCESS CODE' if en else 'TU CÓDIGO PRIVADO DE ACCESO'
    helptext='Keep this code private. Share only the audience QR with your guests.' if en else 'Guarda este código. Comparte con el público únicamente el QR de asistentes.'
    notice=('TEST ONLY · No real payment or event booking. This environment is for functional testing; venue capacity and commercial features still require validation.' if en else 'SOLO PRUEBAS · Sin cobro ni contratación reales. Este entorno es para comprobar el funcionamiento; el aforo en recinto y las prestaciones comerciales aún requieren validación.')
    content=f'''<tr><td class="mail-pad" style="padding:28px 36px;background:#211335;color:white"><p style="margin:0 0 16px;font-size:10px;font-weight:bold;letter-spacing:2px;color:#d4ff39">{'TEST PLAN ACTIVATION' if en else 'ACTIVACIÓN DEL PLAN DE PRUEBA'}</p><h1 class="mail-title" style="margin:0;font-size:36px;line-height:1.15;letter-spacing:-1px;color:#fff">{escape(title)}</h1></td></tr><tr><td class="mail-pad" style="padding:28px 36px"><p style="margin:0 0 14px;font-size:16px;font-weight:bold">{'Hello' if en else 'Hola'} {escape(data['name'])},</p><p style="margin:0;font-size:15px;line-height:1.85;color:#62586c">{intro}</p><p style="margin:24px 0 8px;font-size:10px;letter-spacing:1.5px;font-weight:bold;color:#7944ff">{code_label}</p><p style="margin:0;padding:18px 12px;border:1px solid #dcd1ee;background:#f8f5fc;text-align:center;font:700 19px/1.5 monospace;color:#211335">{escape(code)}</p><p style="margin:12px 0 24px;font-size:12px;line-height:1.7;color:#756980">{helptext}</p>{button(AREA,'Access my test event →' if en else 'Acceder a mi evento de prueba →')}<h2 style="font-size:18px;margin:28px 0 10px">{escape(data['event'])}</h2><p style="margin:0;font-size:13px;line-height:1.8;color:#62586c">{escape(data['venue'])} · {escape(data['city'])}<br>{escape(store.hours(row))}</p>{breakdown(row,lang)}<p style="margin:24px 0 0;padding-top:18px;border-top:1px solid #e8e1f1;font-size:11px;line-height:1.8;color:#756980">{notice}</p></td></tr>'''
    msg=EmailMessage();msg['From']='CrowdPixel <info@dalstonlabs.es>';msg['Reply-To']='info@dalstonlabs.es';msg['To']=row['email']
    msg['Subject']=('TEST' if en else 'PRUEBA')+' · '+title+' · CrowdPixel Lite'
    msg['Message-ID']=f"<lite-trial-activation-{row['id']}-{row['generation']}@dalstonlabs.es>"
    plain=title+'\n\n'+intro+'\n\n'+code_label+'\n'+code+'\n\n'+AREA+'\n\n'+data['event']+' · '+data['venue']+'\n'+store.hours(row)+'\n\n'+'\n'.join(k+': '+v for k,v in totals(row,lang))+'\n\n'+notice+'\ninfo@dalstonlabs.es'
    msg.set_content(plain);msg.add_alternative(document(lang,title,content,AREA,notice),subtype='html')
    return msg


def process():
    if not store.configured():
        return
    # Do not advertise a usable area when its isolated engine is unavailable.
    with urlopen(os.environ['LITE_GATEWAY'].rstrip('/')+'/health',timeout=3) as response:
        if response.status!=200:return
    owner=os.environ['STRIPE_TEST_RECIPIENT'].lower()
    with store.tx() as db:
        db.execute('''INSERT OR IGNORE INTO trial_activations(booking,created)
          SELECT b.id,? FROM bookings b JOIN payment_receipts r ON r.booking=b.id
          WHERE b.state='paid' AND r.sandbox=1 AND b.ends>? AND lower(b.email)=?''',(time.time(),time.time(),owner))
        row=db.execute('''SELECT b.*,r.subtotal,r.discount,r.tax,r.total,a.generation
          FROM trial_activations a JOIN bookings b ON b.id=a.booking JOIN payment_receipts r ON r.booking=b.id
          WHERE a.mailed IS NULL AND a.due<=? AND b.state='paid' AND r.sandbox=1 AND b.ends>? AND lower(b.email)=? LIMIT 1''',(time.time(),time.time(),owner)).fetchone()
        if not row:return
        db.execute('UPDATE trial_activations SET attempts=attempts+1,due=? WHERE booking=?',(time.time()+120,row['id']))
    mail_transport.deliver(activation_message(row,store.code(row)))
    with store.tx() as db:
        db.execute('UPDATE trial_activations SET mailed=? WHERE booking=?',(time.time(),row['id']))
        # The activation email already contains the receipt. Avoid a second access email.
        db.execute("UPDATE deliveries SET sent=coalesce(sent,?) WHERE booking=? AND kind='Acceso'",(time.time(),row['id']))

"""Transactional email rendering. Never renders user input without escaping."""
import json
import os
from copy import deepcopy
from html import escape
from pathlib import Path

CATALOG = json.loads((Path(__file__).parent / 'catalog.json').read_text())
BASE = 'https://crowdpixel.es'
CONTACT = 'info@dalstonlabs.es'


def customer_email(lead):
    catalog = deepcopy(CATALOG)
    pricing_file = Path(os.environ.get('LITE_PRICING_FILE','/var/lib/crowdpixel-lite/pricing.json'))
    if pricing_file.exists():
        prices = json.loads(pricing_file.read_text())
        for name, price in prices.items():
            if name in catalog['plans']: catalog['plans'][name]['price'] = str(price)
    plan_name = lead.get('plan', 'SALA')
    plan = catalog['plans'][plan_name]
    contact = lead['kind'] == 'contact'
    title = 'Tu próximo momento empieza aquí.' if contact else f'Descubre CrowdPixel {"Lite · " if plan_name != "PRODUCIDO" else ""}{plan_name.title()}.'
    intro = ('Hemos recibido tu mensaje. El equipo de Dalston Labs te responderá personalmente.' if contact else
             f'Gracias por interesarte en {plan_name}. Aquí tienes la información para preparar tu próximo evento. Puedes responder a este correo para contarnos fecha, recinto y número de asistentes.')
    if plan_name == 'DEMO' and not contact:
        intro += ' Hemos registrado tu solicitud de acceso. Te contactaremos con los siguientes pasos; este correo no activa una cuenta.'
    greeting = 'Hola' + (' ' + lead['nombre'].strip() if lead.get('nombre','').strip() else '') + ','
    if not contact and plan_name in ['SALA','CLUB','STAGE']:
        intro = f'Gracias por tu interés en CrowdPixel Lite. Tal y como nos has solicitado, aquí tienes la información y la tarifa del Plan {plan_name}. {plan["description"]}'
    price = plan.get('price')
    price_line = f'<p style="font-size:24px;font-weight:bold;color:#5830c8;margin:16px 0 0">{escape(price)}</p>' if price else '<p style="font-size:14px;color:#5a5968;margin:16px 0 0">Tarifa: nuestro equipo te enviará una propuesta para tu evento.</p>'
    selected = '' if contact else f'''<tr><td style="padding:28px 30px;background:#f3f0fc;border-left:5px solid #7944ff">
      <p style="font-size:12px;letter-spacing:2px;color:#5830c8;margin:0 0 10px">TU SELECCIÓN</p>
      <h2 style="font-size:28px;margin:0 0 12px;color:#171321">{escape(plan_name)}</h2>
      <p style="margin:0 0 16px;line-height:1.6;color:#4c4858">{escape(plan['description'])}</p>
      <p style="margin:0;font-size:17px;font-weight:bold;color:#171321">{escape(plan['connections'])} conexiones · {escape(plan['effects'])} efectos · {escape(plan['zones'])} {'zona' if plan_name == 'DEMO' else 'zonas'}</p>{price_line}</td></tr>'''
    paid = plan_name in ['SALA','CLUB','STAGE']
    includes = f'<li>Hasta <strong>{plan["connections"]} conexiones simultáneas</strong> (+10 % de margen suave).</li><li><strong>{plan["effects"]} efectos de luz sincronizados</strong> y <strong>{plan["zones"]} zonas</strong> independientes.</li><li><strong>Consola web autoservicio</strong> desde cualquier ordenador o tablet, modo ensayo previo y guión de activación.</li><li><strong>Informe PDF post-evento</strong> con el resumen de la activación.</li>' if paid else ''
    details = '' if contact else f'''<tr><td style="padding:30px 30px 0">
      {('<h2 style="font-size:21px;margin:0 0 16px;color:#171321">Todo lo que incluye.</h2><ul style="padding-left:20px;font-size:15px;line-height:1.9;color:#4c4858">'+includes+'</ul>') if paid else ''}
      <h2 style="font-size:20px;margin:24px 0 10px;color:#171321">Un QR. Todo el público conectado.</h2>
      <p style="font-size:15px;line-height:1.8;color:#4c4858">Solo necesitas un código QR en pantalla o en sala para que el público entre en segundos y conviertas sus móviles en parte del show, sin pulseras LED, sin mesa DMX y sin instalaciones en el recinto.</p>
      <h2 style="font-size:20px;margin:24px 0 10px;color:#171321">Dale tu toque.</h2><p style="font-size:15px;line-height:1.8;color:#4c4858">Puedes añadir módulos opcionales bajo presupuesto: <strong>Módulo de patrocinio</strong> con presencia de marca en entrada y cierre, <strong>Marca blanca</strong>, <strong>Show a medida</strong> u <strong>Operador remoto</strong> de Dalston Labs.</p>
      {('<p style="font-size:15px;line-height:1.8;color:#4c4858">Si tu evento supera las 1.000 personas o requiere sincronización audio-reactiva, editor de recintos y operador presencial, también trabajamos en modalidad <strong>CrowdPixel Producido a medida</strong>.</p>') if plan_name=='STAGE' else ''}
      <h2 style="font-size:20px;margin:24px 0 10px;color:#171321">Tu siguiente paso.</h2><p style="font-size:15px;line-height:1.8;color:#4c4858">Prueba la Demo de mesa con 5 móviles, acceso permanente y personalización con tu logo y colores. Si ya tienes fecha para tu evento, responde a este correo indicando <strong>fecha, ciudad y recinto</strong> y coordinamos los siguientes pasos.</p></td></tr>'''
    html = f'''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>CrowdPixel Lite</title></head><body style="margin:0;padding:0;background:#eeedf3;font-family:Arial,Helvetica,sans-serif">
    <div style="display:none;max-height:0;overflow:hidden;opacity:0">{escape(intro)}</div>
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eeedf3"><tr><td align="center" style="padding:24px 12px">
    <table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#fff;border-radius:20px;overflow:hidden">
    <tr><td style="padding:26px 30px"><a href="{BASE}/lite/"><img src="{BASE}/lite/assets/crowdpixel-home-logo.png" alt="CrowdPixel" width="168" style="display:block;border:0;max-width:100%"></a><p style="font-size:12px;color:#5830c8;letter-spacing:3px;margin:8px 0 0;font-weight:bold">LITE · POWERED BY DALSTON LABS</p></td></tr>
    <tr><td style="background:#211335;padding:36px 30px"><p style="margin:0 0 16px;font-size:12px;letter-spacing:2px;color:#d4ff39">EL PÚBLICO ES PARTE DEL SHOW</p><h1 style="margin:0;font-size:36px;line-height:1.14;letter-spacing:-1px;color:#fff">{escape(title)}</h1></td></tr>
    <tr><td><img src="{BASE}/lite/assets/hero-crowd-phones.jpg" alt="Una audiencia ilumina el evento con sus móviles" width="600" style="display:block;width:100%;height:auto;border:0"></td></tr>
    <tr><td style="padding:28px 30px"><p style="margin:0;font-size:16px;line-height:1.75;color:#4c4858"><strong style="color:#211335">{escape(greeting)}</strong><br><br>{escape(intro)}</p></td></tr>{selected}{details}
    <tr><td style="padding:30px"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#d4ff39" style="border-radius:8px"><a href="mailto:{CONTACT}?subject=Mi%20evento%20%C2%B7%20CrowdPixel%20Lite" style="display:inline-block;padding:17px 24px;color:#171321;text-decoration:none;font-size:15px;font-weight:bold">Hablemos de tu evento ↗</a></td></tr></table><p style="font-size:13px;line-height:1.8;color:#625b70;margin:20px 0 0">¿Quieres verlo en una reunión? <a href="{BASE}/lite/#planes" style="color:#5830c8">Descubre la Demo de 5 móviles.</a><br>También puedes responder directamente a este correo.</p></td></tr>
    <tr><td style="padding:24px 30px;background:#f6f5f9;font-size:12px;line-height:1.8;color:#716b7e"><strong style="color:#211335">CrowdPixel · Dalston Labs</strong><br><a href="{BASE}/lite/" style="color:#5830c8;text-decoration:none">crowdpixel.es/lite</a> · {CONTACT}<br>Recibes este mensaje porque has solicitado información en nuestra web. No te hemos suscrito a una lista comercial.</td></tr>
    </table></td></tr></table></body></html>'''
    text = greeting + '\n\n' + intro + '\n\n'
    if not contact:
        text += f"{plan_name}: {plan['connections']} conexiones, {plan['effects']} efectos, {plan['zones']} zonas.\n{plan['description']}\nTarifa: {price or 'Te enviaremos una propuesta para tu evento.'}\n\n"
        if paid:
            text += '+10 % de margen suave. Consola web autoservicio desde ordenador o tablet, modo ensayo previo, guión de activación e informe PDF post-evento.\n\n'
        text += 'Cómo se activa: QR en pantalla o en sala, sin pulseras LED, sin mesa DMX y sin instalaciones en el recinto.\n\nOpcionales bajo presupuesto: Módulo de patrocinio (presencia de marca en entrada y cierre), Marca blanca, Show a medida y Operador remoto de Dalston Labs.\n\nSiguiente paso: solicita la Demo gratuita de mesa (5 móviles, permanente, con tu logo y colores) o responde indicando fecha, ciudad y recinto para preparar tu evento.\n'
        if plan_name == 'STAGE':
            text += 'Para más de 1.000 personas o necesidades de audio-reactivo, editor de recintos y operador presencial: CrowdPixel Producido a medida.\n'
    text += f'\n\nResponde a {CONTACT}\n{BASE}/lite/\nRecibes este correo por tu solicitud. No te hemos suscrito a una lista comercial.'
    return ('CrowdPixel Lite · Hemos recibido tu mensaje' if contact else f'Tu tarifa de CrowdPixel Lite · Plan {plan_name}' if paid else f'CrowdPixel Lite · Información {plan_name}'), text, html


def internal_email(lead):
    fields = ['kind', 'plan', 'email', 'companyType', 'nombre', 'empresa', 'telefono', 'mensaje', 'addon']
    text = '\n'.join(f'{key}: {lead[key]}' for key in fields if lead.get(key))
    return f"CrowdPixel Lite · Nueva solicitud · {('Contacto' if lead['kind']=='contact' else lead.get('plan','Consulta'))}", text, '<h1>Nueva solicitud · CrowdPixel Lite</h1><pre style="white-space:pre-wrap">' + escape(text) + '</pre>'


if __name__ == '__main__':
    out = Path(__file__).resolve().parents[1] / 'previews'
    out.mkdir(exist_ok=True)
    for plan in CATALOG['plans']:
        (out / f'email-{plan.lower()}.html').write_text(customer_email({'kind':'tariff','plan':plan,'email':'preview@example.com','nombre':'Ana'})[2])
    (out / 'email-contacto.html').write_text(customer_email({'kind':'contact','email':'preview@example.com','nombre':'Ana'})[2])

"""Table-based transactional email components, with the supplied brand artwork."""
from html import escape
import re

BASE = 'https://crowdpixel.es'
CONTACT = 'info@dalstonlabs.es'


def brand_header(url=BASE+'/lite/'):
    return f'''<tr><td style="padding:0 28px;border-top:4px solid #7944ff;background:#fff"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td><a href="{escape(url,quote=True)}" style="text-decoration:none"><img src="{BASE}/lite/assets/crowdpixel-official.png" width="220" height="124" alt="CrowdPixel · Powered by Dalston Labs" style="display:block;border:0;width:220px;height:auto;max-width:100%"></a></td><td style="padding:0 0 0 8px;font:800 27px/1 Arial,Helvetica,sans-serif;letter-spacing:1px;color:#7944ff">LITE</td></tr></table></td></tr>'''


def button(url, label):
    return f'''<table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#d4ff39" style="border-radius:4px"><a href="{escape(url,quote=True)}" style="display:inline-block;padding:17px 24px;color:#211335;text-decoration:none;font:700 14px/1.4 Arial,Helvetica,sans-serif">{escape(label)}</a></td></tr></table>'''


def document(lang, preheader, content, url, footer):
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light"><title>CrowdPixel Lite</title><style>@media only screen and (max-width:480px){{.mail-pad{{padding-left:22px!important;padding-right:22px!important}}.mail-title{{font-size:36px!important}}.mail-price{{font-size:24px!important}}}}</style></head><body style="margin:0;padding:0;background:#eeedf2;font-family:Arial,Helvetica,sans-serif;color:#211335"><div style="display:none;max-height:0;overflow:hidden;opacity:0">{escape(preheader)}</div><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eeedf2"><tr><td align="center" style="padding:24px 12px"><table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px;background:#fff">{brand_header(url)}{content}<tr><td class="mail-pad" style="padding:28px 36px;background:#f6f5f8;border-top:1px solid #e8e4ed"><p style="margin:0 0 9px;font-size:13px;font-weight:bold;color:#211335">CrowdPixel Lite · Dalston Labs</p><p style="margin:0;font-size:12px;line-height:1.9;color:#756c80"><a href="mailto:{CONTACT}" style="color:#5830c8;text-decoration:none">{CONTACT}</a> &nbsp;·&nbsp; <a href="{escape(url,quote=True)}" style="color:#5830c8;text-decoration:none">crowdpixel.es/lite</a></p><p style="margin:15px 0 0;font-size:11px;line-height:1.7;color:#8b8295">{escape(footer)}</p></td></tr></table></td></tr></table></body></html>'''


def information_mail(*, lang, label, price, description, greeting, intro, sections, stats, contact, c, url):
    en = lang == 'en'
    title = ('Your message' if en else 'Tu consulta') if contact else ('Tabletop demo' if en else 'Demo de mesa') if label=='DEMO' else ('Bespoke production' if en else 'Producción a medida') if label in ('PRODUCIDO','PRODUCED') else 'Plan '+label
    kicker = 'INFORMATION REQUEST' if en else 'INFORMACIÓN SOLICITADA'
    price_text = price if price and not contact else ''
    hero = f'''<tr><td class="mail-pad" style="padding:30px 36px 32px;background:#211335;color:#fff"><p style="margin:0 0 16px;font-size:10px;font-weight:bold;letter-spacing:2px;color:#baa6da">{kicker}</p><h1 class="mail-title" style="margin:0;font-size:44px;line-height:1.08;letter-spacing:-1.6px;color:#fff">{escape(title)}</h1>'''
    if price_text:
        price_parts=re.split(r"(?=\(\+)",price_text,maxsplit=1)
        shown_price=escape(price_parts[0].strip())+(f'<span style="font-size:12px;font-weight:normal;white-space:nowrap"> {escape(price_parts[1])}</span>' if len(price_parts)>1 else "")
        hero += f'<p class="mail-price" style="margin:18px 0 0;font-size:28px;line-height:1.4;font-weight:bold;color:#d4ff39">{shown_price}</p>'
    hero += '</td></tr>'
    if not contact:
        hero += f'''<tr><td><img src="{BASE}/lite/assets/hero-crowd-phones.jpg" width="600" height="180" alt="{'An audience illuminating the venue with their phones' if en else 'El público ilumina el recinto con sus móviles'}" style="display:block;width:100%;height:180px;object-fit:cover;border:0"></td></tr>'''
    content=hero+f'''<tr><td class="mail-pad" style="padding:30px 36px 26px"><p style="margin:0 0 14px;font-size:17px;color:#211335;font-weight:bold">{escape(greeting)}</p><p style="margin:0;font-size:15px;line-height:1.85;color:#62586c">{escape(intro)}</p></td></tr>'''
    if stats and not contact:
        cells=''.join(f'<td width="33%" valign="top" style="padding:18px 8px;text-align:center;border-right:1px solid #e6deef"><p style="margin:0 0 7px;font-size:25px;font-weight:bold;color:#211335">{escape(str(value))}</p><p style="margin:0;font-size:10px;line-height:1.5;color:#756980">{escape(name)}</p></td>' for value,name in stats)
        content+=f'<tr><td class="mail-pad" style="padding:0 36px 12px"><table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="background:#f6f2fc;border-top:2px solid #7944ff"><tr>{cells}</tr></table></td></tr>'
    for heading,body in sections:
        if isinstance(body,list):
            rows=''.join(f'<tr><td valign="top" width="34" style="padding:13px 10px 13px 0;color:#7944ff;font-size:11px;font-weight:bold;border-bottom:1px solid #eee9f2">{n:02d}</td><td style="padding:11px 0;font-size:14px;line-height:1.8;color:#62586c;border-bottom:1px solid #eee9f2">{escape(item)}</td></tr>' for n,item in enumerate(body,1))
            details=f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{rows}</table>'
        else:
            details=f'<p style="margin:0;font-size:14px;line-height:1.85;color:#62586c">{escape(body)}</p>'
        content+=f'<tr><td class="mail-pad" style="padding:22px 36px 4px">'+(f'<h2 style="margin:0 0 12px;font-size:18px;line-height:1.4;letter-spacing:-.3px;color:#211335">{escape(heading)}</h2>' if heading else '')+details+'</td></tr>'
    from urllib.parse import quote
    content+=f'''<tr><td class="mail-pad" style="padding:28px 36px 32px">{button('mailto:'+CONTACT+'?subject='+quote(c['ctasubject']), c['cta'])}<p style="margin:17px 0 0;font-size:12px;line-height:1.8;color:#756980">{escape(c['reply'])}</p></td></tr>'''
    return document(lang,intro,content,url,c['footer'])

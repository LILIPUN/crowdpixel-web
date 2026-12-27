"""Personalised transactional email in the language selected on the landing."""
import json
import os
from copy import deepcopy
from html import escape
from pathlib import Path
from urllib.parse import quote
from email_design import information_mail

CATALOG=json.loads((Path(__file__).parent/'catalog.json').read_text())
BASE='https://crowdpixel.es'
CONTACT='info@dalstonlabs.es'
COPY={
'es':{
 'hello':'Hola','title':'Tu próximo momento empieza aquí.','eyebrow':'EL PÚBLICO ES PARTE DEL SHOW',
 'intro':'Gracias por tu interés en CrowdPixel Lite. Tal y como nos has solicitado, aquí tienes la información y la tarifa del Plan {plan}.',
 'contact':'Hemos recibido tu mensaje. El equipo de Dalston Labs te responderá personalmente.',
 'demo':'Hemos registrado tu solicitud de acceso a la Demo de 5 móviles. Te contactaremos con los siguientes pasos; este correo no activa una cuenta.',
 'produced':'Hemos recibido tu solicitud de una producción a medida. Responde con fecha, ciudad, recinto y necesidades para preparar tu propuesta.',
 'selected':'TU SELECCIÓN','connections':'conexiones','effects':'efectos','zones':'zonas','zone':'zona',
 'quote':'Tarifa: nuestro equipo te enviará una propuesta para tu evento.',
 'included':'Qué incluye el plan','buffer':'+10 % de margen suave',
 'feature1':'Hasta {connections} conexiones simultáneas ({buffer}).',
 'feature2':'{effects} efectos de luz sincronizados y {zones} zonas independientes.',
 'feature3':'Consola web autoservicio desde cualquier ordenador o tablet, modo ensayo previo y guión de activación.',
 'feature4':'Informe PDF post-evento con el resumen de la activación.',
 'how':'Cómo se activa',
 'howbody':'Solo necesitas un código QR en pantalla o en sala para que el público entre en segundos y conviertas sus móviles en parte del show, sin pulseras LED, sin mesa DMX y sin instalaciones en el recinto.',
 'addons':'Opciones para tu evento',
 'addonsbody':'Puedes añadir módulos opcionales bajo presupuesto: Módulo de patrocinio con presencia de marca en entrada y cierre, Marca blanca, Show a medida u Operador remoto de Dalston Labs.',
 'large':'Si tu evento supera las 1.000 personas o requiere sincronización audio-reactiva, editor de recintos y operador presencial, también trabajamos en modalidad CrowdPixel Producido a medida.',
 'next':'Si ya tienes fecha',
 'nextbody':'Prueba la Demo de mesa con 5 móviles, acceso permanente y personalización con tu logo y colores. Si ya tienes fecha para tu evento, responde a este correo indicando fecha, ciudad y recinto y coordinamos los siguientes pasos.',
 'cta':'Consultar disponibilidad →','ctasubject':'Mi evento · CrowdPixel Lite',
 'democta':'Descubre la Demo de 5 móviles.','reply':'También puedes responder directamente a este correo.',
 'footer':'Recibes este mensaje porque has solicitado información en nuestra web. No te hemos suscrito a una lista comercial.',
 'subject':'Tu tarifa de CrowdPixel Lite · Plan {plan}', 'contactsubject':'CrowdPixel Lite · Hemos recibido tu mensaje',
 'infosubject':'CrowdPixel Lite · Información {plan}'
},
'en':{
 'hello':'Hello','title':'Your next standout moment starts here.','eyebrow':'YOUR AUDIENCE IS PART OF THE SHOW',
 'intro':'Thank you for your interest in CrowdPixel Lite. As requested, here are the details and pricing for the {plan} plan.',
 'contact':'We have received your message. The Dalston Labs team will reply personally.',
 'demo':'We have received your request for access to the 5-phone demo. We will contact you with the next steps; this email does not activate an account.',
 'produced':'We have received your request for a bespoke production. Reply with your date, city, venue and requirements so we can prepare a proposal.',
 'selected':'YOUR SELECTION','connections':'connections','effects':'effects','zones':'zones','zone':'zone',
 'quote':'Pricing: our team will send you a proposal for your event.',
 'included':'What your plan includes','buffer':'+10% soft buffer',
 'feature1':'Up to {connections} simultaneous connections ({buffer}).',
 'feature2':'{effects} synchronised light effects and {zones} independent zones.',
 'feature3':'Self-service web console from any computer or tablet, rehearsal mode and an activation script.',
 'feature4':'Post-event PDF report with a summary of the activation.',
 'how':'How it works',
 'howbody':'Display a QR code on screen or around the venue so your audience can join in seconds and turn their phones into part of the show, with no LED wristbands, DMX desk or installation at the venue.',
 'addons':'Options for your event',
 'addonsbody':'Optional add-ons are available on request: a Sponsorship module with brand placement on the welcome and closing screens, White-label branding, a Bespoke show or a Remote Dalston Labs operator.',
 'large':'For events with more than 1,000 people, or productions that need audio-reactive synchronisation, a venue editor and an on-site operator, we also offer bespoke CrowdPixel Produced.',
 'next':'If you have a date in mind',
 'nextbody':'Try the tabletop demo with 5 phones, permanent access and your own logo and colours. If your event date is confirmed, reply with the date, city and venue and we will coordinate the next steps.',
 'cta':'Check availability →','ctasubject':'My event · CrowdPixel Lite',
 'democta':'Discover the 5-phone demo.','reply':'You can also reply directly to this email.',
 'footer':'You received this message because you requested information on our website. We have not subscribed you to a marketing list.',
 'subject':'Your CrowdPixel Lite pricing · {plan} plan','contactsubject':'CrowdPixel Lite · We have received your message',
 'infosubject':'CrowdPixel Lite · {plan} information'
}}
EN_DESCRIPTIONS={
 'DEMO':'Present the experience in sales meetings with your client’s logo and colours.',
 'SALA':'For corporate events, weddings, awards ceremonies and intimate venues.',
 'CLUB':'For brand parties, clubs, conventions and mid-sized concerts.',
 'STAGE':'For auditoriums, major galas, arenas and indoor festivals.',
 'PRODUCIDO':'Bespoke production with the Dalston Labs team.'}


def customer_email(lead):
    lang='en' if lead.get('language')=='en' else 'es'
    c=COPY[lang];catalog=deepcopy(CATALOG)
    pricing=Path(os.environ.get('LITE_PRICING_FILE','/var/lib/crowdpixel-lite/pricing.json'))
    if pricing.exists():
        for name,price in json.loads(pricing.read_text()).items():
            if name in catalog['plans']:catalog['plans'][name]['price']=str(price)
    key=lead.get('plan','SALA');plan=catalog['plans'][key]
    paid=key in ['SALA','CLUB','STAGE'];contact=lead['kind']=='contact'
    name=lead.get('nombre','').strip();greeting=c['hello']+(' '+name if name else '')+','
    label='PRODUCED' if lang=='en' and key=='PRODUCIDO' else key
    description=EN_DESCRIPTIONS[key] if lang=='en' else plan['description']
    connections=plan['connections'].replace('1.000','1,000') if lang=='en' else plan['connections']
    price=plan.get('price')
    if lang=='en' and price:
        price=price.replace('(+ IVA) por evento','(+ VAT) per event').replace('Gratis','Free').replace('Propuesta personalizada','Custom proposal')
    intro=c['contact'] if contact else c['intro'].format(plan=label) if paid else c['demo'] if key=='DEMO' else c['produced']
    if paid:intro+=' '+description
    sections=[]
    if paid:
        features=[c['feature1'].format(connections=connections,buffer=c['buffer']),c['feature2'].format(effects=plan['effects'],zones=plan['zones']),c['feature3'],c['feature4']]
        sections.append((c['included'],features))
    if not contact:
        sections.extend([(c['how'],c['howbody']),(c['addons'],c['addonsbody'])])
        if key=='STAGE':sections.append(('',c['large']))
        sections.append((c['next'],c['nextbody']))
    url=BASE+('/lite/en/' if lang=='en' else '/lite/')
    stats=f'{connections} {c["connections"]} · {plan["effects"]} {c["effects"]} · {plan["zones"]} {c["zone"] if key=="DEMO" else c["zones"]}'
    if key=='PRODUCIDO':stats='Bespoke production' if lang=='en' else 'Producción a medida'
    metrics=[(connections,c['connections']),(plan['effects'],c['effects']),(plan['zones'],c['zones'])] if key!='PRODUCIDO' else []
    html=information_mail(lang=lang,label=label,price=price or c['quote'],description=description,
                          greeting=greeting,intro=intro,sections=sections,stats=metrics,
                          contact=contact,c=c,url=url)
    text=greeting+'\n\n'+intro+'\n\n'
    if not contact:text+=label+'\n'+description+'\n'+stats+'\n'+(price or c['quote'])+'\n\n'
    for heading,body in sections:text+=heading+'\n'+('\n'.join(body) if isinstance(body,list) else body)+'\n\n'
    text+=CONTACT+'\n'+url+'\n'+c['reply']+'\n'+c['footer']
    return c['contactsubject'] if contact else c['subject'].format(plan=label) if paid else c['infosubject'].format(plan=label),text,html


def internal_email(lead):
    fields=['language','kind','plan','email','companyType','nombre','empresa','telefono','mensaje','addon']
    text='\n'.join(f'{key}: {lead[key]}' for key in fields if lead.get(key))
    label='Contacto' if lead['kind']=='contact' else lead.get('plan','Consulta')
    return f'CrowdPixel Lite · Nueva solicitud · {label}',text,'<h1>Nueva solicitud · CrowdPixel Lite</h1><pre style="white-space:pre-wrap">'+escape(text)+'</pre>'


if __name__=='__main__':
    out=Path(__file__).resolve().parents[1]/'previews';out.mkdir(exist_ok=True)
    for lang in ['es','en']:
        for plan in CATALOG['plans']:
            (out/f'email-{plan.lower()}{"-en" if lang=="en" else ""}.html').write_text(customer_email({'kind':'tariff','plan':plan,'email':'preview@example.com','nombre':'Ana','language':lang})[2])
        (out/f'email-contacto{"-en" if lang=="en" else ""}.html').write_text(customer_email({'kind':'contact','email':'preview@example.com','nombre':'Ana','language':lang})[2])

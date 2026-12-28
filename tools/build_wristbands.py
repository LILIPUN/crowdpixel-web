"""Build the two approved comparison pages separately from the home and Lite."""
import json
import re
from html import escape
from seo import ROOT, BASE, WRISTBANDS, sitemap, page_graph

URLS = [BASE + path for path in WRISTBANDS]

ES = {
 'actions': ['Ver cómo funciona', 'Hablar de mi evento'],
 'workflow': 'Cómo participa el público',
 'workflow_end': 'con su móvil.',
 'related': ['<p class="context-link">Así se prepara una <a href="/luces-moviles-conciertos/">ola de luz por sectores en un concierto</a>.</p>', '<p class="context-link">Si tu equipo va a lanzar los efectos, compara los <a href="/lite/#planes">planes de CrowdPixel Lite</a>.</p>'],

 'title': 'Alternativa a las pulseras LED para eventos | CrowdPixel',
 'desc': 'Compara pulseras LED y móviles para tu evento. Descubre cómo sincronizar las pantallas del público y qué necesitas para llevar CrowdPixel a tu recinto.',
 'headline': ('La alternativa a las pulseras LED.', 'Está en tu bolsillo.'),
 'intro': '¿Pulseras LED o móviles? Con CrowdPixel, el público escanea un QR y sus pantallas forman una coreografía de luz. Te ahorras repartir y recoger dispositivos en el recinto.',
 'concept': ('Un QR en la pantalla del escenario. La gente saca el móvil, escanea el código y se suma al show. Llega el estribillo y una ola de color recorre la grada, sección a sección.',
             'Para el equipo de producción, el trabajo empieza en el recinto. Hay que probar la conexión, decidir dónde se verá el QR y ensayar la señal para que el público levante los móviles.'),
 'benefits': ('Seis decisiones', 'antes de encender la grada.'),
 'cards': [
    ('¿Cuándo elegir móviles en vez de pulseras LED?', 'Cuando quieras evitar el reparto de dispositivos y el público pueda conectarse por QR. Si necesitas que participen personas sin móvil, valora también las pulseras.'),
    ('¿Cómo se entra?', 'Coloca el QR en las pantallas, las entradas o las mesas. Dale al público tiempo para abrir la experiencia.'),
    ('¿Se pueden crear olas por zonas?', 'Sí. Divide el recinto en sectores y prepara el orden de encendido. Prueba la ola desde el punto de vista de la grada y de la cámara principal.'),
    ('¿Hay cobertura?', 'Prueba la conexión desde la pista y las gradas. Una sala vacía no reproduce la demanda de red de un evento lleno.'),
    ('¿Cómo comparo el coste de las dos opciones?', 'Pide presupuestos para el mismo evento. En pulseras, incluye dispositivos, transporte y reparto. En móviles, concreta conexiones simultáneas, creatividad, pruebas de red y operación.'),
    ('¿Quién da la señal?', 'Acuerda con el artista o el presentador cuándo pedir al público que levante el móvil. Ensáyalo con el equipo técnico.')
 ],
 'comparison': ('¿Pulseras LED o móviles?', 'Depende del momento.'),
 'lead': 'Si quieres que el público tenga las manos libres durante todo el concierto, las pulseras tienen ventaja. Si buscas que la grada se ilumine en un momento concreto sin repartir dispositivos, CrowdPixel aprovecha los móviles que ya están allí.',
 'column': 'Pulseras LED',
 'rows': [
    ('Fuente de luz','LED en la muñeca','Pantalla del móvil'),
    ('Antes de abrir puertas','Preparar las pulseras y el sistema de control','Colocar el QR y probar la red por zonas'),
    ('Acceso','Reparto en la entrada o en los asientos','Cada asistente escanea el QR'),
    ('Durante el show','Manos libres para bailar o grabar','El público levanta el móvil con la pantalla activa'),
    ('Patrocinio','Marca impresa en la pulsera','Identidad visual en la app y colores de marca en las pantallas'),
    ('Al terminar','Recogida si se van a reutilizar','Cada asistente se lleva su móvil'),
    ('Qué presupuestar','Dispositivos, transporte, control y personal de reparto','Conexiones simultáneas, cobertura, ensayo y operación')
 ]
}
EN = {
 'actions': ['See how it works', 'Discuss your options'],
 'workflow': 'How the audience joins',
 'workflow_end': 'on their phones.',
 'related': ['<p class="context-link">See how to cue <a href="/en/concert-phone-light-show/">a wave of light at a concert</a>.</p>', '<p class="context-link">If your team will trigger the effects, compare <a href="/lite/en/#planes">CrowdPixel Lite plans</a>.</p>'],

 'title': 'LED wristband alternative for live events | CrowdPixel',
 'desc': 'Compare LED wristbands and phone light shows for your event. See how CrowdPixel synchronises audience screens and what to check before you go live.',
 'headline': ('An alternative to LED wristbands.', 'Right in your pocket.'),
 'intro': 'LED wristbands or phones? With CrowdPixel, fans scan a QR code and their screens become part of the light show. There are no wristbands to hand out or collect.',
 'concept': ('A QR code appears on the stage screen. Fans take out their phones, scan the code and join the show. As the chorus starts, a wave of colour sweeps through the stands, section by section.',
             'For the production team, it starts at the venue. Test the connection, decide where to display the QR code and rehearse the cue for fans to raise their phones.'),
 'benefits': ('Six decisions', 'before the crowd lights up.'),
 'cards': [
    ('When are phones a good alternative to LED wristbands?', 'Phones work well when guests can join by QR code and you want to avoid handing out devices. Consider wristbands if people without phones need to take part.'),
    ('How do guests join?', 'Display the QR code on screens, tickets or tables. Give the audience time to open the experience.'),
    ('Can the light travel across sections?', 'Yes. Map out the sections and choose the order in which they light up. Check the wave from the stands and from the main camera position.'),
    ('Is there coverage?', 'Test the connection on the floor and in the stands. An empty venue cannot replicate the network load of a full house.'),
    ('How do I compare costs?', 'Get quotes for the same event. Include wristbands, delivery and distribution on one side. For phones, specify peak connections, creative work, network tests and show operation.'),
    ('Who gives the cue?', 'Agree when the artist or host will ask the crowd to raise their phones. Rehearse it with your technical team.')
 ],
 'comparison': ('LED wristbands or phones?', 'It depends on the moment.'),
 'lead': 'Wristbands have the edge if fans need both hands free throughout the show. To light up the stands for a particular moment without handing out devices, CrowdPixel uses the phones already in the room.',
 'column':'LED wristbands',
 'rows': [
    ('Light source','LEDs on the wrist','Phone screen'),
    ('Before doors open','Prepare the wristbands and control system','Display the QR code and test coverage by section'),
    ('Joining in','Hand out bands at the door or place them on seats','Each guest scans the QR code'),
    ('During the show','Hands free to dance or film','Fans raise their phones with the screen active'),
    ('Sponsorship','Brand printed on the wristband','Branded app and sponsor colours on screens'),
    ('After the event','Collect reusable bands','Guests take their phones home'),
    ('What to budget for','Devices, shipping, control and distribution staff','Concurrent connections, coverage, rehearsal and operation')
 ]
}


def substitute(html, pattern, values):
    matches = list(re.finditer(pattern, html))
    assert len(matches) == len(values), pattern
    for m, value in reversed(list(zip(matches, values))):
        html = html[:m.start(1)] + escape(value,quote=False) + html[m.end(1):]
    return html


def section(html, name, changes):
    start = html.index('id="'+name+'"')
    stop = html.index('</section>',start)
    part = html[start:stop]
    for pattern, values in changes:
        part = substitute(part, pattern, values)
    return html[:start]+part+html[stop:]


def render(en):
    copy = EN if en else ES
    # The comparison pages use the approved pre-3A layout.
    original = (ROOT/'tools/templates'/('wristbands-en.html' if en else 'wristbands-es.html')).read_text()
    # The comparison page uses the six benefit cards for its own questions.
    h = re.sub(r'<div class="grid6" id="faq-home">.*?</div></div>(?=<p class="context-link">)', '', original, flags=re.S)
    related = iter(copy['related'])
    h = re.sub(r'<p class="context-link">.*?</p>', lambda _: next(related), h)
    h = section(h, 'como', [(r'<h2 [^>]+>([^<]+)', [copy['workflow']+' ']),
                            (r'<span class="thin">([^<]+)', [copy['workflow_end']])])
    h = section(h, 'scroll-hero', [
        (r'<a [^>]*class="btn btn-(?:primary|ghost)">([^<]+)', copy['actions']),
        (r'<h1>([^<]+)', [copy['headline'][0]]),
        (r'<h1>[^<]+<span class="thin">([^<]+)', [copy['headline'][1]]),
        (r'<p class="hero-sub">([^<]+)', [copy['intro']])])
    h = section(h, 'concepto', [(r'<p class="reveal d[23]">([^<]+)</p>',copy['concept'])])
    for key, name in [('benefits','beneficios'),('comparison','comparativa')]:
        first, second = copy[key]
        h = section(h, name, [(r'<h2 [^>]+>([^<]+)', [first+' ']),
                             (r'<span class="thin">([^<]+)',[second])])
    h = section(h,'beneficios',[(r'<h3>([^<]+)',[q for q,a in copy['cards']]),
                                (r'<p>([^<]+)',[a for q,a in copy['cards']])])
    h = section(h,'comparativa',[
        (r'<p class="lead reveal d2">([^<]+)',[copy['lead']]),
        (r'</th><th>([^<]+)',[copy['column']]),
        (r'<td[^>]*>([^<]+)',[v for row in copy['rows'] for v in row])])

    # Inherit the home graph and only update page-local entities.
    url = URLS[en]
    block = re.search(r'<script type="application/ld\+json">(.*?)</script>',h,re.S)
    nodes = {n['@type']:n for n in json.loads(block[1])['@graph']}
    questions = [{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}}
                 for q,a in copy['cards']]
    data = page_graph(WRISTBANDS[en], copy['title'], copy['desc'], nodes['FAQPage']['audience'],
                      nodes['HowTo'], questions)
    h = h[:block.start(1)] + data + h[block.end(1):]
    for pattern, values in [
        (r'<title>([^<]+)',[copy['title']]),
        (r'<meta (?:name|property)="(?:og:title|twitter:title)" content="([^"]+)',[copy['title']]*2),
        (r'<meta (?:name|property)="(?:description|og:description|twitter:description)" content="([^"]+)',[copy['desc']]*3),
        (r'<meta property="og:url" content="([^"]+)',[url]),
        (r'<link rel="canonical" href="([^"]+)',[url]),
        (r'<link rel="alternate" hreflang="[^"]+" href="([^"]+)',[URLS[0],URLS[1],URLS[0]]),
        (r'class="language-link" href="([^"]+)', ['/'+path for path in WRISTBANDS])]:
        h = substitute(h, pattern, values)

    h = re.sub(r'<link [^>]+https://fonts\.[^>]+>\n?', '', h)
    context_css = '<link rel="stylesheet" href="/assets/context-2d.css">'
    h = h.replace(context_css, '<link rel="stylesheet" href="/lite/assets/fonts.css">\n' + context_css)
    sports_link = ('<a href="/en/sports-fan-engagement/">Digital tifos without LED wristbands</a>' if en else
                   '<a href="/fan-engagement-deportivo/">Tifos digitales sin pulseras LED</a>')
    video_label = 'See how phones light up the stands' if en else 'Ver cómo se ilumina la grada con móviles'
    h = re.sub(r'(<p class="context-link" data-show-links><a href="[^"]+">).*?</p>',
               lambda m: m[1] + video_label + '</a>' + sports_link + '</p>', h)
    h = re.sub(r'(?<=")(?:\.\./)?assets/', '/assets/', h)
    h = h.replace("url('assets/", "url('/assets/")
    return h


if __name__ == '__main__':
    for i, path in enumerate(WRISTBANDS):
        (ROOT/path).mkdir(exist_ok=True, parents=True)
        (ROOT/path/'index.html').write_text(render(bool(i)))
    sitemap()

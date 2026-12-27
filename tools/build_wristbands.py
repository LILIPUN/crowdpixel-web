"""Build the two approved comparison pages separately from the home and Lite."""
import json
import re
from html import escape
from seo import ROOT, BASE, WRISTBANDS, sitemap

URLS = [BASE + path for path in WRISTBANDS]

ES = {
 'title': 'Alternativa a las pulseras LED para eventos | CrowdPixel',
 'desc': 'Compara pulseras LED y móviles para tu evento. Descubre cómo sincronizar las pantallas del público y qué necesitas para llevar CrowdPixel a tu recinto.',
 'headline': ('La alternativa a las pulseras LED.', 'Está en tu bolsillo.'),
 'intro': 'CrowdPixel sincroniza las pantallas de los móviles del público para crear una coreografía de luz en conciertos, festivales y eventos.',
 'concept': ('Un QR en la pantalla del escenario. La gente saca el móvil, escanea el código y se suma al show. Llega el estribillo y una ola de color recorre la grada, sección a sección.',
             'Para el equipo de producción, el trabajo empieza en el recinto. Hay que probar la conexión, decidir dónde se verá el QR y ensayar la señal para que el público levante los móviles.'),
 'benefits': ('Seis decisiones', 'antes de encender la grada.'),
 'cards': [
    ('¿En qué momento?', 'Elige una señal que todos reconozcan. El primer acorde, la salida del equipo o el final de una cuenta atrás.'),
    ('¿Cómo se entra?', 'Coloca el QR en las pantallas, las entradas o las mesas. Dale al público tiempo para abrir la experiencia.'),
    ('¿Qué se va a ver?', 'Diseña una ola por sectores, ilumina la sala con los colores de la marca o haz que todas las pantallas cambien a la vez.'),
    ('¿Hay cobertura?', 'Prueba la conexión desde la pista y las gradas. Una sala vacía no reproduce la demanda de red de un evento lleno.'),
    ('¿Cuántos participan?', 'Calcula cuántos móviles se conectarán al mismo tiempo. El aforo del recinto es solo el punto de partida.'),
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
 'title': 'LED wristband alternative for live events | CrowdPixel',
 'desc': 'Compare LED wristbands and phone light shows for your event. See how CrowdPixel synchronises audience screens and what to check before you go live.',
 'headline': ('An alternative to LED wristbands.', 'Right in your pocket.'),
 'intro': 'CrowdPixel synchronises audience phone screens to create a light show at concerts, festivals and live events.',
 'concept': ('A QR code appears on the stage screen. Fans take out their phones, scan the code and join the show. As the chorus starts, a wave of colour sweeps through the stands, section by section.',
             'For the production team, it starts at the venue. Test the connection, decide where to display the QR code and rehearse the cue for fans to raise their phones.'),
 'benefits': ('Six decisions', 'before the crowd lights up.'),
 'cards': [
    ('When does it happen?', 'Pick a cue everyone recognises. The first chord, the team walking out or the end of a countdown.'),
    ('How do guests join?', 'Display the QR code on screens, tickets or tables. Give the audience time to open the experience.'),
    ('What will fans see?', 'Send a wave through the stands, fill the room with brand colours or change every screen at once.'),
    ('Is there coverage?', 'Test the connection on the floor and in the stands. An empty venue cannot replicate the network load of a full house.'),
    ('How many will join?', 'Estimate how many phones will connect at once. Venue capacity is just the starting point.'),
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
    original = (ROOT/('en/index.html' if en else 'index.html')).read_text()
    h = section(original, 'scroll-hero', [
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
    home = BASE + ('en/' if en else '')
    block = re.search(r'<script type="application/ld\+json">(.*?)</script>',h,re.S)
    graph = json.loads(block[1])
    nodes = {n['@type']:n for n in graph['@graph']}
    nodes['BreadcrumbList']['itemListElement'].append({'@type':'ListItem','position':2,'name':copy['title'].split(' | ')[0],'item':url})
    nodes['Service']['description'] = copy['desc']
    nodes['VideoObject']['url'] = url
    graph['@graph'].append({'@type':'FAQPage','url':url,'mainEntity':[
        {'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in copy['cards']]})
    h = h[:block.start(1)] + json.dumps(graph,ensure_ascii=False,indent=2) + h[block.end(1):]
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
    h = h.replace('</head>', '<link rel="stylesheet" href="/lite/assets/fonts.css">\n</head>')
    h = re.sub(r'(?<=")(?:\.\./)?assets/', '/assets/', h)
    h = h.replace("url('assets/", "url('/assets/")
    return h


if __name__ == '__main__':
    for i, path in enumerate(WRISTBANDS):
        (ROOT/path).mkdir(exist_ok=True, parents=True)
        (ROOT/path/'index.html').write_text(render(bool(i)))
    sitemap()

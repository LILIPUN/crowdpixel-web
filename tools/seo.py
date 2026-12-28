"""Static discovery metadata shared by both bilingual builds (stdlib only)."""
import json
import re
from html import escape, unescape
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://crowdpixel.es/'
PAGES = {
    '': (
        'CrowdPixel | Show de luces con móviles para eventos',
        'Sincroniza los móviles del público en conciertos, festivales y estadios. Descubre una alternativa a las pulseras LED y cuéntanos cómo será tu evento.',
        'Coreografía de luz con CrowdPixel',
        'Los móviles del público se iluminan al ritmo del espectáculo.'),
    'en/': (
        'CrowdPixel | Smartphone light shows for live events',
        'Turn phones into a synchronised light show at concerts, festivals and stadiums. Explore an alternative to LED wristbands and tell us about your event.',
        'A CrowdPixel audience light show',
        'Audience phones light up together during a live show.'),
    'lite/': (
        'CrowdPixel Lite | Show de luces para bodas y eventos',
        'Crea un show de luces con móviles para bodas, salas y eventos de empresa. Prueba la demo de CrowdPixel Lite y controla los efectos desde la consola web.',
        'CrowdPixel Lite en una sala de eventos',
        'Las pantallas de los asistentes se sincronizan para crear una coreografía de luz en la sala.'),
    'lite/en/': (
        'CrowdPixel Lite | Phone light shows for weddings and events',
        'Create a phone light show for weddings, clubs and corporate events. Try the CrowdPixel Lite demo and control synchronised effects from the web console.',
        'CrowdPixel Lite at a live event',
        'Guests’ phone screens light up in sync to create a shared light show across the venue.'),
}


def video(path):
    lite = path.startswith('lite/')
    # First versioned delivery of each video, pending confirmation of premiere dates.
    return {
        '@type': 'VideoObject', 'name': PAGES[path][2], 'description': PAGES[path][3],
        'thumbnailUrl': BASE + ('lite/assets/crowdpixel-video-poster.jpg' if lite else 'assets/seo/hero.webp'),
        'contentUrl': BASE + ('lite/assets/crowdpixel-experience.mp4' if lite else 'assets/VIDEO%20HERO%204.mp4'),
        'duration': 'PT35.008S' if lite else 'PT4.733S',
        'uploadDate': '2026-12-27' if lite else '2026-07-06',
    }


WRISTBANDS = ('alternativa-pulseras-led/', 'en/led-wristband-alternative/')
CONCERTS = ('luces-moviles-conciertos/', 'en/concert-phone-light-show/')
BRAND = ('activaciones-marca-eventos/', 'en/event-brand-activations/')
LITE_EVENTS = (
    'lite/luces-moviles-bodas/',
    'lite/en/wedding-phone-light-show/',
    'lite/luces-eventos-corporativos/',
    'lite/en/corporate-event-light-show/',
    'lite/luces-discotecas-fiestas-dj/',
    'lite/en/nightclub-dj-phone-light-show/',
    'lite/show-luces-wedding-planners/',
    'lite/en/light-shows-for-wedding-planners/',
    'lite/luces-galas-entregas-premios/',
    'lite/en/awards-ceremony-light-show/',
    'lite/conciertos-salas-pequenas/',
    'lite/en/small-venue-concerts/',
)
LOGO_GRADA = ('tu-logo-en-la-grada/', 'en/your-logo-in-the-stands/')
WATCH = (
    'video/show-luces-moviles/',
    'en/video/concert-phone-light-show/',
    'lite/video/show-luces-qr/',
    'lite/en/video/qr-code-light-show/',
)
SITEMAP_PATHS = (*PAGES, *WRISTBANDS, *CONCERTS, *BRAND, *LITE_EVENTS, *LOGO_GRADA, *WATCH, 'fan-engagement-deportivo/', 'en/sports-fan-engagement/')


def watch_metadata(path):
    html = (ROOT/path/'index.html').read_text()
    raw, = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    return next(n for n in json.loads(raw)['@graph'] if n['@type']=='VideoObject')


def sitemap():
    ns = 'http://www.google.com/schemas/sitemap/0.9'
    v = 'http://www.google.com/schemas/sitemap-video/1.1'
    ET.register_namespace('video', v)
    root = ET.Element('urlset', xmlns=ns)
    for path in SITEMAP_PATHS:
        entry = ET.SubElement(root, 'url')
        ET.SubElement(entry, 'loc').text = BASE + path
        if path not in PAGES and path not in WATCH:
            continue
        clip = ET.SubElement(entry, '{%s}video' % v)
        data = watch_metadata(path) if path in WATCH else video(path)
        for tag, key in [('thumbnail_loc','thumbnailUrl'), ('title','name'),
                         ('description','description'), ('content_loc','contentUrl')]:
            ET.SubElement(clip, '{%s}%s' % (v, tag)).text = data[key]
    ET.indent(root)
    ET.ElementTree(root).write(ROOT/'discovery/sitemap.xml', encoding='utf-8', xml_declaration=True)


def page_graph(path, title, description, audience, howto, questions=None):
    """Build one localized page about a stable service. FAQPage is a WebPage."""
    lite = path.startswith('lite/')
    en = path.startswith(('en/', 'lite/en/'))
    language = 'en' if en else 'es'
    home = 'en/' if en else ''
    service_path = ('lite/' if lite else '') + home
    service_url = BASE + service_path
    service_name = 'CrowdPixel Lite' if lite else 'CrowdPixel'
    url = BASE + path
    org, site, brand = BASE+'#organization', BASE+'#website', BASE+'#brand'
    page = {
        '@type': 'FAQPage' if questions else 'WebPage',
        '@id': url+'#webpage', 'url': url, 'name': title, 'description': description,
        'inLanguage': language, 'isPartOf': {'@id': site}, 'publisher': {'@id': org},
        'about': {'@id': service_url+'#service'}, 'audience': audience,
        'video': {'@id': url+'#video'}, 'hasPart': {'@id': url+'#howto'},
    }
    if questions:
        page['mainEntity'] = questions
    else:
        page['mainEntity'] = page['about']
    # Sitemap entries are bilingual pairs, Spanish followed by English.
    index = SITEMAP_PATHS.index(path)
    if index % 2 != int(en):
        raise ValueError('Unexpected translation order for '+path)
    alternate = SITEMAP_PATHS[index-1 if en else index+1]
    page['translationOfWork' if en else 'workTranslation'] = {'@id': BASE+alternate+'#webpage'}
    nodes = [
        {'@type':'Organization', '@id':org, 'name':'Dalston Labs', 'url':'https://www.dalstonlabs.es/',
         'logo':BASE+'assets/logos/logo%20dalston%20labs%20turquesa.png', 'areaServed':'España',
         'brand':{'@type':'Brand','@id':brand,'name':'CrowdPixel','url':BASE,
                  'logo':BASE+'lite/assets/crowdpixel-home-logo.png'},
         'contactPoint':{'@type':'ContactPoint','email':'hola@dalstonlabs.es','contactType':'sales'}},
        {'@type':'WebSite','@id':site,'name':'CrowdPixel','url':BASE,'publisher':{'@id':org},'inLanguage':['es','en']},
        {'@type':'Service','@id':service_url+'#service','name':service_name,'url':service_url,
         'provider':{'@id':org},'brand':{'@id':brand},'description':PAGES[service_path][1],
         'serviceType':'Synchronised phone light shows' if en else 'Shows de luz sincronizada con móviles'},
        page,
        {**video(service_path),'@id':url+'#video','inLanguage':language,'url':url},
        {**howto,'@id':url+'#howto','inLanguage':language},
    ]
    trail = [('CrowdPixel', BASE+home)]
    if lite:
        trail.append((service_name, service_url))
    if path != service_path:
        trail.append((title.split(' | ')[0], url))
    if len(trail) > 1:
        page['breadcrumb'] = {'@id':url+'#breadcrumb'}
        nodes.append({'@type':'BreadcrumbList','@id':url+'#breadcrumb','itemListElement':[
            {'@type':'ListItem','position':i,'name':label,'item':item}
            for i,(label,item) in enumerate(trail,1)]})
    return json.dumps({'@context':'https://schema.org','@graph':nodes}, ensure_ascii=False, indent=2).replace('<',r'\u003c')


def graph(path, html):
    lite, en = path.startswith('lite/'), path.endswith('en/')
    url = BASE + path
    brand = 'CrowdPixel Lite' if lite else 'CrowdPixel'
    if lite:
        section = html.split('id="como-funciona"', 1)[1].split('</section>', 1)[0]
        steps = re.findall(r'<h3>([^<]+)</h3>\s*<p>([^<]+)</p>', section)
    else:
        section = html.split('id="tecnologia"', 1)[1].split('</section>', 1)[0]
        instructions = re.search(r'<p[^>]*>([^<]+)</p>', section)[1]
        labels = ('Seat QR code','CrowdPixel app','Light cue') if en else ('QR por asiento','App CrowdPixel','Señal de luz')
        steps = list(zip(labels, re.split(r'(?<=\.) ', instructions), strict=True))
    if len(steps) != 3:
        raise ValueError('Check workflow markup in '+url)
    howto = {'@type':'HowTo','name':('How to use ' if en else 'Cómo usar ')+brand,
             'step':[{'@type':'HowToStep','name':unescape(h),'text':unescape(p)} for h,p in steps]}
    audience = {'@type':'Audience','audienceType':'Event organisers, agencies and venues' if en else 'Organizadores de eventos, agencias y recintos'}
    questions = None
    if lite:
        pairs = re.findall(r'<summary>([^<]+)<span[^>]*>\+</span></summary><div class="faq-answer"><p>([^<]+)</p>', html)
        if not pairs or len(pairs) != html.count('<summary>'):
            raise ValueError('Check FAQ markup in '+url)
        questions = [{'@type':'Question','name':unescape(q),'acceptedAnswer':{'@type':'Answer','text':unescape(a)}} for q,a in pairs]
    else:
        cards = html.split('id="faq-home">',1)[1].split('</section>',1)[0]
        pairs = re.findall(r'<h3>([^<]+)</h3><p>([^<]+)</p>', cards)
        if len(pairs) != 3:
            raise ValueError('Check home FAQ in '+url)
        questions = [{'@type':'Question','name':unescape(q),'acceptedAnswer':{'@type':'Answer','text':unescape(a)}} for q,a in pairs]
    return page_graph(path, *PAGES[path][:2], audience, howto, questions)


def clean(html):
    return re.sub(r'<!-- seo:start -->.*?<!-- seo:end -->\n?', '', html, flags=re.S)


def publish(path, html):
    html = clean(html)
    title, desc = PAGES[path][:2]
    en, lite = path.endswith('en/'), path.startswith('lite/')
    image = BASE+'assets/seo/'+('lite' if lite else 'home')+'.jpg'
    hero = '/assets/seo/'+('lite' if lite else 'hero')+'.webp'
    meta = {'description':desc,'og:title':title,'og:description':desc,'og:type':'website',
            'og:url':BASE+path,'og:site_name':'CrowdPixel','og:locale':'en_GB' if en else 'es_ES',
            'og:locale:alternate':'es_ES' if en else 'en_GB','og:image':image,'og:image:width':'1200',
            'og:image:height':'630','og:image:type':'image/jpeg','og:image:alt':PAGES[path][2],
            'twitter:card':'summary_large_image','twitter:title':title,'twitter:description':desc,
            'twitter:image':image,'twitter:image:alt':PAGES[path][2]}
    lines = ['<!-- seo:start -->', '<title>'+escape(title)+'</title>',
             f'<link rel="preload" href="{hero}" as="image" type="image/webp" fetchpriority="high">',
             '<link rel="icon" href="/favicon.ico" sizes="32x32">',
             '<link rel="icon" type="image/png" sizes="192x192" href="/assets/seo/icon-192.png">',
             '<link rel="apple-touch-icon" href="/assets/seo/icon-180.png">',
             '<link rel="manifest" href="/site.webmanifest">']
    for key, value in meta.items():
        attr = 'property' if key.startswith('og:') else 'name'
        lines.append(f'<meta {attr}="{key}" content="{escape(value)}">')
    lines.extend(['<script type="application/ld+json">'+graph(path,html)+'</script>', '<!-- seo:end -->',''])
    (ROOT/path/'index.html').write_text(html.replace('</head>', '\n'.join(lines)+'</head>'))

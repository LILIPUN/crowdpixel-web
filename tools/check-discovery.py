"""Read-only deployment checks. Opt in to IndexNow only after verifying production."""
import argparse
import json
import re
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from seo import BASE, PAGES, WATCH, watch_metadata, ROOT, SITEMAP_PATHS, WRISTBANDS, CONCERTS, BRAND, LITE_EVENTS, LOGO_GRADA
from build_wristbands import ES, EN

parser = argparse.ArgumentParser()
parser.add_argument('--base', default=BASE)
parser.add_argument('--indexnow', action='store_true', help='Notify IndexNow of the sitemap URLs')
args = parser.parse_args()
base = args.base.rstrip('/')+'/'


def check(ok, path):
    if not ok:
        raise SystemExit('Unexpected response at '+base+path)
    print('OK', path or '/')


directory = ROOT/'discovery'
key, = [f for f in directory.glob('*.txt') if re.fullmatch('[a-f0-9]{32}', f.stem)]
for name in ['robots.txt','llms.txt','llms-full.txt',key.name,'sitemap.xml','site.webmanifest']:
    with urlopen(base+name, timeout=15) as r:
        expected = {'sitemap.xml':'application/xml','site.webmanifest':'application/manifest+json'}.get(name,'text/plain')
        check(r.status==200 and r.headers.get_content_type()==expected and
              r.read()==(directory/name).read_bytes(), name)
titles = {path: meta[0] for path, meta in PAGES.items()}
titles.update(zip(WRISTBANDS, [ES['title'], EN['title']]))
titles.update(zip(CONCERTS, ['Luces con móviles para conciertos y festivales | CrowdPixel', 'Phone light shows for concerts and festivals | CrowdPixel']))
titles.update(zip(BRAND, ['Activaciones de marca en eventos con móviles | CrowdPixel', 'Event brand activations with audience phones | CrowdPixel']))
titles.update(zip(LITE_EVENTS, [
    'Luces con móviles para bodas y primer baile | CrowdPixel Lite',
    'Wedding phone light show for your first dance | CrowdPixel Lite',
    'Luces con móviles para eventos corporativos | CrowdPixel Lite',
    'Phone light shows for corporate events | CrowdPixel Lite',
    'Show de luces patrocinado para DJ y discotecas | CrowdPixel Lite',
    'Sponsored phone light shows for DJs and clubs | CrowdPixel Lite',
    'Show de luces para wedding planners | CrowdPixel Lite',
    'Light shows for wedding planners | CrowdPixel Lite',
    'Luces con móviles para galas y entregas de premios | CrowdPixel Lite',
    'Phone light shows for galas and awards ceremonies | CrowdPixel Lite',
    'Luces con móviles para conciertos en salas pequeñas | CrowdPixel Lite',
    'Phone light shows for small music venues | CrowdPixel Lite',
]))
titles.update(zip(LOGO_GRADA, [
    'Tu logo en la grada con los móviles del público | CrowdPixel',
    'Your logo in the stands with a phone light show | CrowdPixel',
]))
titles.update({path:watch_metadata(path)['name'] for path in WATCH})
titles.update({'fan-engagement-deportivo/': 'Tifo digital y fan engagement en estadios | CrowdPixel', 'en/sports-fan-engagement/': 'Digital tifos and stadium fan engagement | CrowdPixel'})
for path in SITEMAP_PATHS:
    with urlopen(base+path, timeout=15) as r:
        html = r.read().decode()
        check(r.status==200 and r.url==base+path and
              f'rel="canonical" href="{BASE+path}"' in html and
              '<title>'+titles[path]+'</title>' in html and
              'noindex' not in (html+r.headers.get('X-Robots-Tag','')).lower() and
              'application/ld+json' in html, path)
missing = 'crowdpixel-check-missing-page-7154/'
try:
    with urlopen(base+missing, timeout=15):
        check(False, missing)
except HTTPError as exc:
    check(exc.code==404, missing)
if args.indexnow:
    if base != BASE:
        raise SystemExit('Only the production URL can submit to IndexNow.')
    payload = {'host':'crowdpixel.es','key':key.stem,'keyLocation':BASE+key.name,
               'urlList':[BASE+p for p in SITEMAP_PATHS]}
    req = Request('https://api.indexnow.org/indexnow', data=json.dumps(payload).encode(),
                  headers={'Content-Type':'application/json; charset=utf-8'})
    with urlopen(req, timeout=20) as r:
        print('IndexNow HTTP', r.status)

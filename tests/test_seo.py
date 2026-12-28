import json
import re
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET
from html import unescape
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
sys.path.insert(0, str(ROOT/'server'))
from seo import BASE, PAGES, WATCH, watch_metadata, graph, SITEMAP_PATHS, WRISTBANDS
from build_wristbands import render


class DiscoveryTest(unittest.TestCase):
    def test_sitemap_and_crawlers(self):
        directory = ROOT/'discovery'
        root = ET.parse(directory/'sitemap.xml')
        self.assertEqual([x.text for x in root.findall('.//{*}loc')], [BASE+x for x in SITEMAP_PATHS])
        for kind in ('content_loc', 'thumbnail_loc'):
            files = root.findall('.//{*}'+kind)
            self.assertEqual(len(files), 4 + len(WATCH))
            for x in files:
                self.assertTrue((ROOT/unquote(x.text.removeprefix(BASE))).is_file())
        robots = (directory/'robots.txt').read_text()
        self.assertIn('Sitemap: '+BASE+'sitemap.xml', robots)
        for bot in 'Googlebot Bingbot OAI-SearchBot GPTBot ChatGPT-User PerplexityBot ClaudeBot Google-Extended Applebot-Extended'.split():
            self.assertIn('User-agent: '+bot+'\n', robots)
        key, = [f for f in directory.glob('*.txt') if re.fullmatch('[a-f0-9]{32}', f.stem)]
        self.assertEqual(key.read_text(),key.stem)
        for f in directory.glob('llms*.txt'):
            self.assertIn('hola@dalstonlabs.es',f.read_text())
            self.assertNotRegex(f.read_text().lower(),r'sin app|sin descarga|€|info@')

    def test_wristbands(self):
        for i,path in enumerate(WRISTBANDS):
            html = (ROOT/path/'index.html').read_text()
            self.assertEqual(html, render(bool(i)))
            self.assertNotRegex(html, r'noindex|nofollow|href="(es|en).html"')
            self.assertIn('rel="canonical" href="'+BASE+path+'"',html)
            self.assertEqual(html.count('<h1>'),1)
            for alt in WRISTBANDS:
                self.assertIn('class="language-link" href="/'+alt+'"', html)
                self.assertIn('href="'+BASE+alt+'"', html)
            for asset in re.findall(r'(?:src|poster)="([^"]+)"',html):
                self.assertTrue(asset.startswith('/assets/'),asset)
                self.assertTrue((ROOT/unquote(asset.split('?')[0][1:])).is_file(),asset)
            raw, = re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)
            faq = next(x for x in json.loads(raw)['@graph'] if x['@type']=='FAQPage')
            self.assertEqual(faq['url'], BASE+path)
            self.assertEqual(len(faq['mainEntity']),6)

    def test_static_pages(self):
        for path, (title, desc, *_) in PAGES.items():
            html = (ROOT/path/'index.html').read_text()
            with self.subTest(path=path):
                for tag in ('title','main','h1','header','footer'):
                    self.assertEqual(len(re.findall('<'+tag+r'\b',html)),1)
                self.assertIn('<title>'+title+'</title>',html)
                self.assertTrue(50 <= len(title) <= 60 and 140 <= len(desc) <= 155)
                self.assertIn('name="description" content="'+desc+'"',html)
                self.assertIn('rel="canonical" href="'+BASE+path+'"',html)
                self.assertIn('property="og:url" content="'+BASE+path+'"',html)
                self.assertNotIn('info@dalstonlabs.es',html)
                raw, = re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)
                self.assertEqual(json.loads(raw),json.loads(graph(path,html)))
                self.assertNotRegex(raw,r'"(price|offers|aggregateRating)"')
                nodes = {n['@type']:n for n in json.loads(raw)['@graph']}
                self.assertEqual(len(nodes['HowTo']['step']),3)
                if path.startswith('lite/'):
                    self.assertNotRegex(html.lower(),r'sin apps?\b|sin descargas?|no apps?\b|€')
                    questions = nodes['FAQPage']['mainEntity']
                    self.assertEqual(len(questions),6)
                    body = unescape(html.split('<body',1)[1])
                    for item in questions:
                        self.assertIn(item['name'],body)
                        self.assertIn(item['acceptedAnswer']['text'],body)
                else:
                    self.assertEqual(len(nodes['FAQPage']['mainEntity']),3)

    def test_landing_preserves_payment_result(self):
        for path in ('lite/', 'lite/en/'):
            html = (ROOT/path/'index.html').read_text()
            self.assertIn('payment-result.js', html)
            self.assertNotIn('store.js', html)
            self.assertIn('id="tarifa-form"', html)

    def test_page_entities_and_translations(self):
        services = {}
        for path in SITEMAP_PATHS:
            with self.subTest(path=path):
                html = (ROOT/path/'index.html').read_text()
                raw, = re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)
                graph_nodes = json.loads(raw)['@graph']
                nodes = {n['@type']:n for n in graph_nodes}
                self.assertEqual(len({n['@id'] for n in graph_nodes}),len(graph_nodes))
                page, = [n for n in graph_nodes if n['@type'] in ('FAQPage','WebPage')]
                url = BASE+path
                self.assertEqual(page['@id'],url+'#webpage')
                self.assertEqual(page['url'],url)
                self.assertEqual(page['name'],unescape(re.search('<title>(.*?)</title>',html)[1]))
                self.assertEqual(page['isPartOf']['@id'],nodes['WebSite']['@id'])
                self.assertEqual(page['publisher']['@id'],nodes['Organization']['@id'])
                self.assertEqual(page['video']['@id'],nodes['VideoObject']['@id'])
                if path in WATCH:
                    self.assertEqual(page['mainEntity'], page['video'])
                    self.assertEqual(nodes['VideoObject'], watch_metadata(path))
                    self.assertEqual(page['inLanguage'], 'en' if 'en/' in path else 'es')
                    self.assertEqual(page['breadcrumb']['@id'], nodes['BreadcrumbList']['@id'])
                    self.assertEqual(nodes['BreadcrumbList']['itemListElement'][-1]['item'], url)
                    self.assertIn('href="'+BASE+WATCH[WATCH.index(path)^1]+'"',html)
                    continue
                self.assertEqual(page['hasPart']['@id'],nodes['HowTo']['@id'])
                lang = re.search(r'<html lang="(es|en)"',html)[1]
                self.assertEqual(page['inLanguage'],lang)
                key, other = ('workTranslation','en') if lang=='es' else ('translationOfWork','es')
                alt, = [x for x in re.findall(r'<link [^>]+>',html) if 'hreflang="'+other+'"' in x]
                self.assertEqual(page[key]['@id'],re.search(r'href="([^"]+)"',alt)[1]+'#webpage')
                service = nodes['Service']
                self.assertEqual(page['about']['@id'],service['@id'])
                self.assertEqual(service['provider']['@id'],nodes['Organization']['@id'])
                self.assertEqual(service['brand']['@id'],nodes['Organization']['brand']['@id'])
                self.assertEqual(service,services.setdefault(service['@id'],service))
                if path in ('','en/'):
                    self.assertNotIn('BreadcrumbList',nodes)
                    self.assertNotIn('breadcrumb',page)
                    self.assertEqual(len(page['mainEntity']),3)
                else:
                    expected = 3 if path in ('fan-engagement-deportivo/', 'en/sports-fan-engagement/') else 6
                    self.assertEqual(len(page['mainEntity']),expected)
                    crumb = nodes['BreadcrumbList']
                    self.assertEqual(page['breadcrumb']['@id'],crumb['@id'])
                    trail = crumb['itemListElement']
                    self.assertGreaterEqual(len(trail),2)
                    self.assertEqual(trail[-1]['item'],url)
                    self.assertEqual([x['position'] for x in trail],list(range(1,len(trail)+1)))
        self.assertEqual(set(services),{BASE+p+'#service' for p in PAGES})

    def test_context_and_visible_answers(self):
        for path in SITEMAP_PATHS:
            with self.subTest(path=path):
                html = (ROOT/path/'index.html').read_text()
                raw, = re.findall(r'<script type="application/ld\+json">(.*?)</script>',html,re.S)
                nodes = {n['@type']:n for n in json.loads(raw)['@graph']}
                main = unescape(html.split('<main',1)[1].split('</main>',1)[0])
                if path in WATCH:
                    video = nodes['VideoObject']
                    self.assertIn('src="/'+video['contentUrl'].removeprefix(BASE)+'"', main)
                    self.assertIn('poster="/'+video['thumbnailUrl'].removeprefix(BASE)+'"', main)
                    self.assertTrue((ROOT/video['caption']['contentUrl'].removeprefix(BASE)).is_file())
                    self.assertEqual(len(video['hasPart']),5)
                    for clip in video['hasPart']:
                        self.assertIn(clip['name'],main)
                        self.assertIn('href="?t='+str(clip['startOffset'])+'"',main)
                        self.assertLess(clip['startOffset'],clip['endOffset'])
                    continue
                for qa in nodes['FAQPage']['mainEntity']:
                    self.assertIn(qa['name'],main)
                    self.assertIn(qa['acceptedAnswer']['text'],main)
                for step in nodes['HowTo']['step']:
                    self.assertIn(step['text'],main)
                links = re.findall(r'<p class="context-link">[^<]*<a href="([^"]+)"',main)
                if path in ('fan-engagement-deportivo/', 'en/sports-fan-engagement/'):
                    links = [u for u in links if not u.startswith('#')]
                    block = re.search(r'<p class="context-link" data-show-links="">(.*?)</p>', main)[1]
                    links.extend(re.findall(r'href="([^"]+)"', block))
                    self.assertEqual(len(set(links)), 4)
                elif path in ('', 'en/'):
                    self.assertTrue({'#rol', '#contacto'}.issubset(links))
                    links = [link for link in links if not link.startswith('#')]
                    self.assertEqual(len(set(links)), 3)
                else:
                    self.assertEqual(len(set(links)), 2)
                for link in links:
                    dst, _, fragment = link.lstrip('/').partition('#')
                    self.assertIn(dst,SITEMAP_PATHS)
                    self.assertNotEqual(path,dst)
                    self.assertEqual('en/' in path,'en/' in dst)
                    if fragment:
                        self.assertIn('id="'+fragment+'"',(ROOT/dst/'index.html').read_text())

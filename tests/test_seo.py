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
from seo import BASE, PAGES, graph, SITEMAP_PATHS, WRISTBANDS
from build_wristbands import render


class DiscoveryTest(unittest.TestCase):
    def test_sitemap_and_crawlers(self):
        directory = ROOT/'discovery'
        root = ET.parse(directory/'sitemap.xml')
        self.assertEqual([x.text for x in root.findall('.//{*}loc')], [BASE+x for x in SITEMAP_PATHS])
        for kind in ('content_loc', 'thumbnail_loc'):
            files = root.findall('.//{*}'+kind)
            self.assertEqual(len(files), 4)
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
                    self.assertNotIn('FAQPage',nodes)

    def test_landing_preserves_payment_result(self):
        for path in ('lite/', 'lite/en/'):
            html = (ROOT/path/'index.html').read_text()
            self.assertIn('payment-result.js', html)
            self.assertNotIn('store.js', html)
            self.assertIn('id="tarifa-form"', html)

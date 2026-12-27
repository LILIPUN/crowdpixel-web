import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote,urlsplit
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from lite_languages import EnglishHTML

class Page(HTMLParser):
    def __init__(self):super().__init__();self.ids=set();self.links=[];self.assets=[];self.alternates={};self.canonical=None;self.language=None;self.selected=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='html':self.language=a.get('lang')
        if tag=='link' and a.get('rel')=='canonical':self.canonical=a['href']
        if tag=='link' and a.get('rel')=='alternate':self.alternates[a['hreflang']]=a['href']
        if a.get('class')=='language-link' and a.get('aria-current')=='page':self.selected.append(a['lang'])
        if tag=='a':self.links.append(a.get('href',''))
        for key in ['src','poster']:
            if key in a:self.assets.append(a[key])
        if tag=='link' and a.get('rel')=='stylesheet':self.assets.append(a['href'])

class LanguageTest(unittest.TestCase):
    def test_static_pages_have_same_controls_and_working_assets(self):
        es=Page();es.feed((ROOT/'lite/index.html').read_text())
        en=Page();en.feed((ROOT/'lite/en/index.html').read_text())
        self.assertEqual(es.ids,en.ids)
        self.assertEqual(en.language,'en');self.assertEqual(en.selected,['en'])
        self.assertEqual(es.selected,['es'])
        self.assertEqual(en.canonical,'https://crowdpixel.es/lite/en/')
        self.assertEqual(en.alternates,{'es':'https://crowdpixel.es/lite/','en':'https://crowdpixel.es/lite/en/','x-default':'https://crowdpixel.es/lite/'})
        for asset in en.assets:
            path=unquote(urlsplit(asset).path)
            target=ROOT/path.lstrip('/') if path.startswith('/') else ROOT/'lite/en'/path
            self.assertTrue(target.exists(),asset)
        self.assertIn('/lite/en/privacy.html',en.links)
        for href in en.links:
            if href.startswith('#'):self.assertIn(href[1:],en.ids)

    def test_home_metadata_navigation_and_assets(self):
        page=Page();page.feed((ROOT/'en/index.html').read_text())
        self.assertEqual(page.canonical,'https://crowdpixel.es/en/')
        self.assertEqual(page.alternates,{'es':'https://crowdpixel.es/','en':'https://crowdpixel.es/en/','x-default':'https://crowdpixel.es/'})
        self.assertEqual(page.selected,['en'])
        self.assertIn('/lite/en/',page.links)
        self.assertIn('mailto:hola@dalstonlabs.es',page.links)
        self.assertFalse(any(link.startswith('tel:') for link in page.links))
        for asset in page.assets:
            if not asset or urlsplit(asset).scheme:continue
            path=unquote(urlsplit(asset).path)
            target=ROOT/path.lstrip('/') if path.startswith('/') else ROOT/'en'/path
            self.assertTrue(target.exists(),asset)

    def test_translation_rejects_missing_copy(self):
        parser=EnglishHTML();parser.feed('<p>Texto nuevo sin traducir</p>')
        self.assertEqual(parser.missing,{'Texto nuevo sin traducir'})

    def test_english_privacy_is_translated_and_returns_to_english(self):
        html=(ROOT/'lite/en/privacy.html').read_text()
        self.assertIn('Privacy for your requests.',html)
        self.assertIn('href="/lite/en/"',html)
        self.assertNotIn('Privacidad de tus solicitudes',html)

if __name__=='__main__':unittest.main()

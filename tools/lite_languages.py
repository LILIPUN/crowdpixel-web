"""Build static English pages with complete, checked editorial translations."""
from seo import clean, publish, sitemap
import json
import re
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
COPY=json.loads((Path(__file__).parent/'lite-en.json').read_text())
UNCHANGED={'ADD-ONS','CLUB','Club','CrowdPixel','CrowdPixel Lite','DALSTON LABS','Dalston Labs ↗','Email','LITE','POWERED BY','Plan','SALA','Sala','STAGE','SYNC','Stage','Wedding / Corporate planner','Z1','Z2','Z3','CrowdPixel ↗','crowdpixel.es ↗','hola@dalstonlabs.es','© CrowdPixel · Powered by Dalston Labs','ES','EN','English','Español'}
UNCHANGED.add('info@dalstonlabs.es')

class EnglishHTML(HTMLParser):
    def __init__(self, copy=None):
        self.copy = COPY if copy is None else copy
        super().__init__(convert_charrefs=True)
        self.parts=[];self.missing=set();self.raw=False
    def translate(self,value):
        key=value.strip()
        if key in self.copy:return value.replace(key,self.copy[key],1)
        if key in UNCHANGED or not re.search('[a-zA-ZáéíóúÁÉÍÓÚñÑ]',key):return value.replace('1.000','1,000')
        self.missing.add(key);return value
    def handle_decl(self,decl):self.parts.append('<!'+decl+'>')
    def handle_comment(self,data):self.parts.append('<!--'+data+'-->')
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag in ['style','script']:self.raw=True
        for key,value in list(attrs.items()):
            if value is None:continue
            if key in ['alt','aria-label','placeholder']:attrs[key]=self.translate(value)
            if tag=='html' and key=='lang':attrs[key]='en'
            if key in ['src','poster','href'] and value and not urlsplit(value).scheme and not value.startswith(('/','#')):attrs[key]='../'+value
            if value=='/lite/privacidad.html':attrs[key]='/lite/en/privacy.html'
            if tag=='a' and key=='href' and value.rstrip('/') in ['https://crowdpixel.es','https://www.crowdpixel.es']:attrs[key]='https://crowdpixel.es/en/'
            if key=='href' and value=='/lite/' and attrs.get('class')!='language-link':attrs[key]='/lite/en/'
            if key=='href' and value.startswith('mailto:'):
                attrs[key]=value.replace('Acceso%20Demo%20CrowdPixel%20Lite','CrowdPixel%20Lite%20Demo%20access').replace('Propuesta%20CrowdPixel%20Producido','CrowdPixel%20Produced%20proposal')
            if value=='https://crowdpixel.es/lite/' and (tag=='meta' or attrs.get('rel')=='canonical'):attrs[key]='https://crowdpixel.es/lite/en/'
        if tag=='meta':
            prop=attrs.get('property',attrs.get('name'))
            if prop in ['description','og:title','og:description']:attrs['content']=self.translate(attrs['content'])
            if prop=='og:locale':attrs['content']='en_GB'
        if attrs.get('class')=='language-link':
            attrs.pop('aria-current',None)
            if attrs.get('lang')=='en':attrs['aria-current']='page'
        self.parts.append('<'+tag+''.join(' '+k+('="'+escape(v,quote=True)+'"' if v is not None else '') for k,v in attrs.items())+'>')
    def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs);self.parts[-1]=self.parts[-1][:-1]+'/>'
    def handle_endtag(self,tag):
        if tag in ['style','script']:self.raw=False
        self.parts.append('</'+tag+'>')
    def handle_data(self,data):self.parts.append(data if self.raw else escape(self.translate(data),quote=False))


def build_english():
    out=ROOT/'lite/en';out.mkdir(exist_ok=True)
    for source,dest in [('index.html','index.html'),('privacidad.html','privacy.html')]:
        html=clean((ROOT/'lite'/source).read_text())
        parser=EnglishHTML();parser.feed(html)
        if parser.missing:raise ValueError('Missing English translations: '+json.dumps(sorted(parser.missing),ensure_ascii=False))
        if dest=='index.html':
            publish('lite/',html)
            publish('lite/en/',''.join(parser.parts))
            sitemap()
        else:
            (out/dest).write_text(''.join(parser.parts))

if __name__=='__main__':build_english()

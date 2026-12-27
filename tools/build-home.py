"""Generate the English home from the existing Spanish home."""
from seo import clean, publish, sitemap
import json
from pathlib import Path
from lite_languages import EnglishHTML,COPY,ROOT

class HomeEnglish(EnglishHTML):
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="video" and a.get("src")=="assets/CROWDPIXEL_SPOT_ES.mp4":a["src"]="assets/CROWDPIXEL_SPOT_EN.mp4"
        if a.get('rel')=='canonical':a['href']='https://crowdpixel.es/en/'
        if tag=='meta' and a.get('property')=='og:url':a['content']='https://crowdpixel.es/en/'
        for k,v in a.items():
            if isinstance(v,str) and 'url(' in v:a[k]=v.replace("url('assets/","url('/assets/").replace('url("assets/','url("/assets/')
        super().handle_starttag(tag,list(a.items()))
    def handle_data(self,data):
        if self.raw:data=data.replace("url('assets/","url('/assets/").replace('url("assets/','url("/assets/')
        super().handle_data(data)

copy={**COPY,**json.loads((Path(__file__).parent/'home-en.json').read_text())}
source=clean((ROOT/"index.html").read_text())
p=HomeEnglish(copy);p.feed(source)
if p.missing:raise ValueError('Missing home translations: '+json.dumps(sorted(p.missing),ensure_ascii=False))
(ROOT/'en').mkdir(exist_ok=True)
publish("",source)
publish("en/", "".join(p.parts))
sitemap()
print('English home generated.')

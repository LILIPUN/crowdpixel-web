"""Final production build after approved editorial and language snapshots."""
import base64
import hashlib
import re
import sys
from pathlib import Path


def build(root, output):
    hashes = {'script': set(), 'style': set()}

    def collect(tag, content):
        digest = hashlib.sha256(content.encode()).digest()
        hashes[tag].add("'sha256-" + base64.b64encode(digest).decode() + "'")

    metrics = (root/'assets/measurement.js').read_text()
    collect('style', re.search(r'<style>(.*?)</style>', metrics, re.S)[1])
    for page in root.rglob('*.html'):
        html = page.read_text()
        html = re.sub(r'<link[^>]+https://fonts\.gstatic\.com[^>]*>', '', html)
        html = re.sub(r'<link rel="preconnect"[^>]+fonts\.googleapis\.com[^>]*>', '', html)
        html = re.sub(r'<link[^>]+fonts\.googleapis\.com[^>]*>', '<link href="/assets/fonts/home.css" rel="stylesheet">', html)
        def external(match):
            tag = re.sub(r' rel="[^"]*"', '', match[0])
            return tag[:-1] + ' rel="noopener noreferrer">'
        html = re.sub(r'<a\b[^>]*target="_blank"[^>]*>', external, html)
        if 'id="tarifa-form"' in html:
            if '/lite/guard.js' not in html:
                html, count = re.subn(r'<script[^>]+src="[^"]*integration\.js', lambda m: '<script defer src="/lite/guard.js"></script>'+m[0], html)
                assert count == 1, page
            html = re.sub(r'/(app|payment-result)\.js\?v=[^"]+',r'/\1.js?v=secure-1',html)
            html = re.sub(r'src="(app|payment-result)\.js\?v=[^"]+',r'src="\1.js?v=secure-1',html)
        html = re.sub(r'<form(?![^>]*method=)', '<form method="post"', html)
        for field, limit in [('nombre',120),('email',254),('empresa',160),('telefono',40),('mensaje',2000)]:
            html = re.sub(f'name="{field}"(?![^>]*maxlength=)', f'name="{field}" maxlength="{limit}"', html)
        html = re.sub(r'name="telefono"(?![^>]*pattern=)', lambda _:r'name="telefono" pattern="[+0-9\(\) .#xX\-]{3,40}"', html)
        page.write_text(html)
        for tag in hashes:
            for attrs, body in re.findall(fr'<{tag}\b([^>]*)>(.*?)</{tag}>',html,re.S):
                if 'src=' not in attrs and 'ld+json' not in attrs:
                    collect(tag, body)
    output.write_text(''.join(f'set ${tag}_hashes "'+' '.join(sorted(values))+'";\n' for tag,values in hashes.items()))


if __name__ == '__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))

"""Check the rendered Pages site with Python's standard library."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re
import json

from build import OUT, SOURCE, ART, items, SECTIONS, home, page

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if 'id' in attr:
            assert attr['id'] not in self.anchors, attr['id']
            self.anchors.add(attr['id'])
        for field in ('href','src','action'):
            if field in attr:
                self.urls.append(attr[field])


def check():
    assert (OUT/'.nojekyll').exists()
    assert len(items) == 94 and len({a['slug'] for a in items}) == 94
    assert sum(len(a['images']) for a in items) == 16
    assert set().union(*SECTIONS.values()) == set(range(len(items)))
    sources = {(OUT/a['path']): SOURCE+'/'+a['slug'] for a in items}
    sources[OUT/'index.html'] = SOURCE
    assert set(OUT.rglob('*.html')) == set(sources), '页面缺失或有未列入目录的页面'
    parsed = {}
    for p in sources:
        parsed[p] = Links()
        parsed[p].feed(p.read_text(encoding='utf-8'))
        assert sources[p] in parsed[p].urls, p
    assert (OUT/'index.html').read_text(encoding='utf-8') == home()
    index = json.loads((OUT/'search.js').read_text(encoding='utf-8').split(' = ',1)[1].strip().rstrip(';'))
    assert len(index['index']) == len(items) and index['topics'] == SECTIONS
    for i, a in enumerate(items):
        p = OUT/a['path']
        assert a['path'] in parsed[OUT/'index.html'].urls
        assert index['index'][i][:3] == [a['title'],a['en'],a['path']]
        html = p.read_text(encoding='utf-8')
        assert html == page(i,a), f'译稿有改动，请重新生成 {p}'
        body = html.split('<div class="copy">')[1].split('<small>')[0]
        assert not re.search(r'\*|__|&gt;|<p>\s*</p>|@|(?<!&)#|https?://', body), p
        assert body.count('<figure') == len(a['images'])
        assert re.search('[一-龥]',body)
        expected = {items[j]['slug']+'.html' for j in {6:[5],14:[17],17:[9,16,86,79,14,15]}.get(i,[])}
        assert set(re.findall(r'href="([^"]+\.html)"',body)) == expected, p
        for related in a['related']:
            assert '../'+items[related]['path'] in parsed[p].urls
    assets = set()
    links = 0
    for p, parser in parsed.items():
        for url in parser.urls:
            if url == sources[p]:
                continue
            q = urlsplit(url)
            assert not (q.netloc or q.scheme or q.path.startswith('/')), (p,url)
            dst = (p.parent/unquote(q.path)).resolve() if q.path else p
            assert dst.is_relative_to(OUT) and dst.is_file(), (p,url)
            if q.fragment:
                assert q.fragment in parsed[dst].anchors, (p,url)
            if dst.parent == OUT/'assets':
                assets.add(dst)
            links += 1
    css = (OUT/'style.css').read_text(encoding='utf-8')
    assets.update(OUT/q for q in re.findall(r'url\(([^)]+)\)',css))
    assert all(p.exists() and p.stat().st_size > 0 for p in assets)
    assert assets == set((OUT/'assets').glob('*'))
    print(f'{len(parsed)} 页，{links} 个内部引用，{len(assets)} 个资源，校验通过。')


if __name__ == '__main__':
    check()

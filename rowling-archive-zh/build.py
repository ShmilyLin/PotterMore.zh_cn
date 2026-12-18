"""Render the translated archive with Python 3.9+, no network or dependencies."""
from html import escape
import json
from pathlib import Path
import re

BASE = Path(__file__).resolve().parent
OUT = BASE.parent / 'docs'
ART = 'writing-by-jk-rowling'
SOURCE = f'https://www.harrypotter.com/{ART}'
CATALOG = json.loads((BASE / 'catalog.json').read_text(encoding='utf-8'))
SECTIONS = {
    '人物与家族': [1,18,19,21,24,28,31,33,35,38,40,42,46,57,61,64,74,77,78,90,92,93],
    '霍格沃茨': [0,19,24,34,37,41,43,46,49,50,51,52,53,55,56,58,60,73,81,90,91,93],
    '魔法学校': [9,14,15,16,17,79,86],
    '魔法与魔杖': [1,8,20,25,27,29,32,37,39,43,44,49,50,51,54,59,66,71,72,73,75,76,80,87,88],
    '神奇生物': [0,3,8,22,23,34,36,45,47,48,52,62,66,76],
    '魔法社会': [2,4,7,10,11,12,13,21,26,30,35,39,41,42,54,55,56,63,64,65,67,68,69,70,71,72,83,84,85,89],
    '魁地奇': [2,5,6,25,82],
}
DRAWS = {
    'drawing-8-10.gif':'J.K.罗琳手书的守护神咒“呼神护卫”',
    'drawing-9-86.gif':'J.K.罗琳签名',
    'drawing-17-2.webp':'世界魔法学校分布图',
    'drawing-18-7.webp':'厄里斯魔镜',
    'drawing-19-3.webp':'哈利和德思礼一家',
    'drawing-22-3.webp':'西弗勒斯·斯内普',
    'drawing-34-2.webp':'皮皮鬼和珀西',
    'drawing-52-2.webp':'差点没头的尼克',
    'drawing-53-2.webp':'分院帽',
    'drawing-64-8.webp':'韦斯莱一家',
    'drawing-74-4.webp':'女贞路街景',
    'drawing-82-5.webp':'魁地奇比赛',
}
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
SIGN = 'J.K.罗琳'
HOME = 'J.K.罗琳原创文集'
DIVIDER = '<div class="divider" aria-hidden="true"><i></i></div>'


def date_zh(date):
    month, day, year = date.split()
    return f'{year}年{MONTHS.index(month)+1}月{int(day[:-2])}日'


def read_article(i, meta):
    rows = (BASE / 'translations' / f'{i}.txt').read_text(encoding='utf-8').splitlines()
    images = {int(k): v for k, v in meta['illustrations'].items()}
    markers = set(images) | ({1} if meta['noIntro'] else set())
    if len(rows) != meta['blocks'] or {j for j,s in enumerate(rows) if s=='@'} != markers:
        raise ValueError(f'{i} 段落数或插图位置与原文不符')
    if any(not s.strip() for j,s in enumerate(rows) if (i,j) != (9,78)):
        raise ValueError(f'{i} 译文有空段')
    return dict(meta, title=rows[0], intro='' if meta['noIntro'] else rows[1],
                rows=rows, images=images, path=ART+'/'+meta['slug']+'.html')


items = [read_article(i, m) for i,m in enumerate(CATALOG)]


def inline(s):
    def link(m):
        slug = m[2].rstrip('/').split('/')[-1]
        target = next(a for a in items if a['slug'] == slug)
        return f'<a href="{target["slug"]}.html">{escape(m[1])}</a>'
    s = escape(s, quote=False).replace(r'\*','&#42;')
    s = re.sub(r'\[([^\]]+)\]\((https://[^ )]+)(?: "[^"]*")?\)', link, s)
    s = re.sub(r'(\*\*|__)(.+?)\1',r'<strong>\2</strong>',s)
    return re.sub(r'\*([^*]+)\*',r'<em>\1</em>',s)


def block(text):
    lines = text.replace('<br />','').replace(r'\n','\n').strip().splitlines()
    parts = []
    pending = []

    def flush():
        if pending:
            parts.append('<p>'+'<br>'.join(pending)+'</p>')
            pending.clear()

    for line in lines:
        line = line.strip()
        if not line or line == '>':
            flush()
        elif line == '***':
            flush()
            parts.append(DIVIDER)
        elif line.startswith('>'):
            flush()
            parts.append(f'<blockquote>{inline(line[1:].strip())}</blockquote>')
        elif re.match(r'^#{1,4} ',line):
            flush()
            tag = 'h2' if line.startswith('## ') else 'h3'
            parts.append(f'<{tag}>{inline(line.lstrip("# "))}</{tag}>')
        else:
            pending.append(inline(line))
    flush()
    return '\n'.join(parts)


def legend(i):
    # Preserve the original artwork and provide Chinese readings for its lettering.
    if i == 8:
        return '<figcaption>呼神护卫</figcaption>'
    if i == 17:
        schools = [9,16,86,79,14,15]
        links = [f'<a href="{items[n]["slug"]}.html">{items[n]["title"]}</a>' for n in schools]
        return '<figcaption class="schools">' + ''.join(links) + '</figcaption>'
    return ''


def body(i, a):
    parts = []
    if a['intro']:
        parts.append('<p class="intro">'+inline(a['intro'])+'</p>')
    for j, row in enumerate(a['rows'][2:],2):
        if j in a['images']:
            name = a['images'][j]
            cls = 'ink' if name.endswith('.gif') else 'drawing'
            parts.append(f'<figure class="{cls}"><img loading="lazy" src="../assets/{name}" alt="{DRAWS[name]}">{legend(i)}</figure>')
        else:
            # Some originals repeat the standfirst as the first sentence of the article.
            if (i,j) in {(15,3), (25,2), (77,2)}:
                if not row.startswith(a['intro']):
                    raise ValueError(f'{i} 重复导语与首段不符')
                row = row[len(a['intro']):]
            parts.append(block(row))
    return '\n'.join(parts)


def shell(content, article=None):
    pre = '../' if article else ''
    title = escape(article['title']+' · '+HOME if article else HOME+' · 哈利·波特')
    tabs = ''.join(f'<a href="{pre}index.html?topic={n}#library">{key}</a>' for n,key in enumerate(SECTIONS))
    ref = SOURCE+('/'+article['slug'] if article else '')
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<link rel="icon" href="{pre}assets/favicon.png">
<link rel="stylesheet" href="{pre}style.css">
<script defer src="{pre}search.js"></script>
<script defer src="{pre}site.js"></script>
</head>
<body class="{'detail' if article else 'hub'}" data-prefix="{pre}">
<a href="#main" class="skip">跳到正文</a>
<header>
<div class="head">
<button type="button" class="menu" aria-label="展开导航" aria-expanded="false" aria-controls="topics" hidden><i></i></button>
<a class="brand" href="{pre}index.html" aria-label="哈利·波特，返回文集首页"><img src="{pre}assets/logo.png" alt="Harry Potter"></a>
<form action="{pre}index.html#library" role="search" method="get" hidden>
<input name="q" type="search" autocomplete="off" placeholder="搜索文章" aria-label="搜索文章标题或正文" aria-controls="results">
<button class="lens" aria-label="搜索"><svg viewBox="0 0 24 24" width="21" height="21" stroke="currentColor" stroke-width="1.6" fill="none" aria-hidden="true"><circle cx="10" cy="10" r="6.5"/><path d="m15 15 6 6"/></svg></button>
<div id="results" hidden></div></form></div>
<nav id="topics" aria-label="文集导航"><a href="{pre}index.html">J.K.罗琳档案</a>{tabs}</nav>
</header>
<main id="main">
{content}
</main>
<footer><a href="{pre}index.html" aria-label="文集首页"><img src="{pre}assets/logo.png" alt="Harry Potter"></a>
<p>非官方简体中文译本　·　<a href="{ref}" lang="zh-CN" rel="noopener">查看英文原文</a></p>
<p>© Wizarding World Digital　·　角色及相关元素 © &amp; ™ Warner Bros. Entertainment Inc.<br>出版版权 © J.K. Rowling</p></footer>
</body></html>
"""


def card(i, pre=''):
    a = items[i]
    return f'''<a class="card" data-id="{i}" href="{pre}{a['path']}">
<div class="art"><img src="{pre}assets/{a['cover']}" alt="" loading="lazy"></div>
<h3>{escape(a['title'])}</h3><span class="author">作者　{SIGN}</span></a>'''


def home():
    a = items[0]
    top = ''.join(card(i) for i in range(1,5))
    grid = '\n'.join(card(i) for i in range(5,len(items)))
    return shell(f"""<div id="opening">
<section class="hero">
<h1>J.K. 罗琳<br>原创文集</h1>
<p>跟随 J.K.罗琳的笔触，探索魔法世界的奥秘</p></section>
<section class="wrap latest"><h2>最新精选</h2>
<div class="spot">
<a href="{a['path']}" class="lake" aria-label="{a['title']}"><img src="assets/{a['cover']}" alt="哈利在大湖深处遇见人鱼"></a>
<div class="panel"><div><span>本期特写</span><h3>{a['title']}</h3><p>{a['intro']}</p>
<span class="author">作者　{SIGN}</span><a class="pill" href="{a['path']}">阅读文章</a></div></div>
</div>
<div class="picks">{top}</div>{DIVIDER}</section></div>
<section id="library" class="wrap">
<h2 id="label">探索更多</h2>
<p id="summary" hidden aria-live="polite"></p>
<div class="grid">{grid}</div>
<button type="button" class="pill" id="more" hidden>加载更多</button>
{DIVIDER}</section>""")


def page(i,a):
    extra = ''
    if a['related']:
        cards = ''.join(card(j, '../') for j in a['related'])
        extra = f'<aside class="wrap">{DIVIDER}<h2>探索更多</h2><div class="grid">{cards}</div></aside>'
    credit = (a['credit'] or '').replace('Harry Potter and the Goblet of Fire','《哈利·波特与火焰杯》')
    content = f"""<article>
<div class="banner">
<div class="scene"><img src="../assets/{a['cover']}" alt="" fetchpriority="high"></div>
<h1>{escape(a['title'])}</h1>
<div class="by">{SIGN} 著</div>
<div class="date"><span>首发于</span> <img src="../assets/pottermore.png" alt="Pottermore"> <span>{date_zh(a['date'])}</span></div>
</div>
<div class="copy">
{body(i,a)}
{DIVIDER}
<small>{'封面　'+escape(credit) if credit else ''}</small>
<a class="pill" href="../index.html">返回文集</a>
</div>
</article>{extra}"""
    return shell(content, a)


def build():
    if set().union(*SECTIONS.values()) != set(range(len(items))):
        raise ValueError('存在未归类的文章')
    (OUT / ART).mkdir(parents=True,exist_ok=True)
    (OUT / '.nojekyll').touch()
    for name in ('site.js', 'style.css'):
        (OUT / name).write_bytes((BASE / name).read_bytes())
    (OUT / 'index.html').write_text(home(),encoding='utf-8')
    search = []
    for i,a in enumerate(items):
        (OUT / a['path']).write_text(page(i,a),encoding='utf-8')
        text = re.sub('<[^>]+>',' ',body(i,a))
        search.append([a['title'],a['en'],a['path'],text])
    data = json.dumps(dict(index=search, topics=SECTIONS),ensure_ascii=False,separators=(',',':'))
    (OUT/'search.js').write_text('const archiveData = '+data+';\n',encoding='utf-8')
    print(f'{len(items)} 篇文章，{sum(len(a["images"]) for a in items)} 处插图。')


if __name__ == '__main__':
    build()

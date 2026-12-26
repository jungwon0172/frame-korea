#!/usr/bin/env python3
"""만든 페이지를 점검한다. 사용법: python3 build/check.py"""
import glob, html, json, os, re, sys, xml.dom.minidom
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
base = json.load(open('build/base.json', encoding='utf-8'))
bad = []; files = [f for f in glob.glob('*.html') + glob.glob('spot/*.html') if not f.startswith('google')]
ids = {f: set(re.findall(r' id="([^"]+)"', open(f, encoding='utf-8').read())) for f in files}
titles, descs, lens = {}, {}, {}
for f in files:
    s = open(f, encoding='utf-8').read(); B = lambda *a: bad.append((f,) + a)
    if s.count('naver-site-verification') != 1 or 'd34b178f54987941e2606896c3229dabea5a05ec' not in s: B('네이버 태그')
    if re.search(r'data-ad-slot|은\(는\)|이\(가\)|을\(를\)|코리아은|코리아이 |1111111111|%%|\{N\}|\[\[|\]\]|\{\{|None', re.sub(r'<script.*?</script>', '', s, flags=re.S)): B('남은 표시', re.search(r'.{20}(data-ad-slot|은\(는\)|이\(가\)|을\(를\)|코리아은|%%|\{N\}|\[\[|\]\]|\{\{|None).{20}', s, re.S))
    if len(re.findall(r'<h1[ >]', s)) != 1: B('h1')
    for j in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S): json.loads(j)
    for a in re.findall(r'(?:href|src)="([^"]+)"', s):
        a = html.unescape(a)
        if re.match(r'https?:|mailto:|data:', a): continue
        u, _, h = a.partition('#'); u = u.split('?')[0]
        t = f if not u else os.path.normpath(u[1:] if u.startswith('/') else os.path.join(os.path.dirname(f), u)) if u != '/' else 'index.html'
        if not os.path.exists(t): B('없는 주소', a)
        elif h and h not in ids.get(t, ()): B('없는 자리', a)
    if len(ids[f]) != len(re.findall(r' id="', s)): B('중복 id')
    if re.search(r'<img(?![^>]* alt=)', s): B('alt 없음')
    t = html.unescape(re.search('<title>(.*?)</title>', s)[1]); h1 = html.unescape(re.sub('<[^>]+>', '', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)[1])); d = re.search('name="description" content="([^"]*)', s)[1]
    if titles.setdefault(t, f) != f: B('제목 중복', titles[t])
    if descs.setdefault(d, f) != f: B('설명 중복', descs[d])
    if f in base:
        n = lambda x: re.sub(r'\d+곳', 'N곳', html.unescape(x))
        if n(t) != n(base[f]['title']): B('제목 바뀜', t, base[f]['title'])
        if h1 != html.unescape(base[f]['h1']): B('h1 바뀜', h1, base[f]['h1'])
    m = re.search(r'<main.*?</main>', s, re.S)[0]; m = re.sub(r'<(script|style|svg|table|template|noscript|select).*?</\1>', '', m, flags=re.S)
    lens[f] = len(re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m)))
    if 'noindex' not in s and not os.path.exists(re.search(r'og:image" content="https://frame-korea.vercel.app/([^"]+)', s)[1]): B('공유 이미지 없음')
for f in base:
    if not os.path.exists(f): bad.append((f, '사라진 페이지'))
locs = re.findall('<loc>https://frame-korea.vercel.app/(.*?)</loc>', open('sitemap.xml').read()); xml.dom.minidom.parse('sitemap.xml'); json.load(open('manifest.webmanifest'))
want = {'' if f == 'index.html' else f for f in files if 'content="noindex' not in open(f, encoding='utf-8').read()}
if set(locs) != want: bad.append(('sitemap', set(locs) ^ want))
sp = sorted((v, k) for k, v in lens.items() if k.startswith('spot/')); ot = sorted((v, k) for k, v in lens.items() if not k.startswith('spot/'))
print('파일', len(files), 'sitemap', len(locs), '\n스팟 글자 최소', sp[:2], '평균', sum(v for v, _ in sp) // len(sp), '\n짧은 페이지', ot[:16])
print('문제', len(bad)); [print(' ', b) for b in bad[:40]]; sys.exit(bool(bad))

#!/usr/bin/env python3
"""프레임 코리아 전체 페이지를 만든다. 사용법: python3 build/build.py"""
import datetime, glob, hashlib, html, json, os, re, shutil, urllib.parse
import art
from data import *

ROOT = os.path.dirname(HERE)
SITE = 'https://frame-korea.vercel.app/'
PUB = 'ca-pub-2557338953436433'
MAIL = 'yjw2172@naver.com'
NAVER = 'd34b178f54987941e2606896c3229dabea5a05ec'
TODAY = datetime.date.today().isoformat()
S = load_spots()
BY = {s['slug']: s for s in S}
N = len(S)
GLOSS = pairs('glossary.txt')
COMBO, AREA = pairs('combos.txt'), pairs('areas.txt')
MONTHS = [l.split('|') for l in read('calendar.txt').split('\n') if l]
PHOTO = {p[0]: p for p in (l.split('|') for l in read('photos.txt').split('\n') if l)}
VISITED = set(read('visited.txt').split()) if os.path.exists(os.path.join(C, 'visited.txt')) else set()
e = lambda t: html.escape(str(t), quote=True)
q = urllib.parse.quote
COURSES = [dict(id=h[0], name=h[1], region=h[2], days=h[3], move=h[4], when=h[5], stops=[l.split('|') for l in b]) for h, b in blocks(read('courses.txt'))]
GUIDES = [('guide-golden-hour', '지역별로 월마다 해 뜨고 지는 시각과 골든아워를 계산한 표'), ('guide-time', '일출, 오전, 노을, 야경 중 언제 가면 좋은지로 찾는 스팟'), ('guide-seasons', '봄 벚꽃부터 겨울 설경까지 계절에 맞춰 찾는 스팟'), ('guide-night', '삼각대, 노출 설정, 시간대까지 야경 촬영 기본기'), ('guide-etiquette', '주민 거주지, 문화재, 드론, 자연 보호구역에서 지킬 점'), ('guide-checklist', '눌러서 표시하는 출발 전 준비 목록')]
NEWG = {h[0]: dict(title=h[1], desc=h[2], body=b) for h, b in blocks(read('guides-new.txt'))}
OLDG = {h[0]: b for h, b in blocks(read('guides-old.txt'))}
LEGAL = {h[0]: b for h, b in blocks(read('legal.txt'))}
GTITLE = {g: BASE[g + '.html']['h1'] for g, _ in GUIDES}
GTITLE.update({g: v['title'] for g, v in NEWG.items()})
GDESC = dict(GUIDES); GDESC.update({g: v['desc'] for g, v in NEWG.items()})
PAGES, OUT = [], {}
DATES_FILE = os.path.join(HERE, 'dates.json')
DATES = json.load(open(DATES_FILE)) if os.path.exists(DATES_FILE) else {}


def digest(b):
    return hashlib.sha1(b if isinstance(b, bytes) else b.encode()).hexdigest()[:8]


def asset(name):
    return open(os.path.join(HERE, 'static', name), encoding='utf-8').read()


CSS, JS = asset('style.css'), asset('script.js')
ICON = {
    'search': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/></svg>',
    'home': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11l8-7 8 7v9h-5v-6H9v6H4z"/></svg>',
    'map': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s7-6.2 7-11a7 7 0 0 0-14 0c0 4.8 7 11 7 11z"/><circle cx="12" cy="10" r="2.4"/></svg>',
    'heart': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7-4.6-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.4-7 10-7 10z"/></svg>',
    'book': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5c3-1 5.500-1 8 1 2.500-2 5-2 8-1v14c-3-1-5.500-1-8 1-2.500-2-5-2-8-1zM12 6v14"/></svg>',
    'moon': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20 14.500A8 8 0 1 1 9.500 4a6.500 6.500 0 0 0 10.500 10.500z"/></svg>',
}


# ---------- 글 꾸미기 ----------
def link(m, r):
    t, label = m.group(1), m.group(2)
    if t in BY:
        t = 'spot/' + t
    assert t.startswith('spot/') and t[5:] in BY or not t.startswith('spot/'), t
    LINKS.add(t.split('#')[0].split('?')[0] + '.html')
    return '<a href="%s%s.html">%s</a>' % (r, t, label)


LINKS = set()


def rich(t, r=''):
    t = e(t).replace('&#x27;', "'")
    t = re.sub(r'\[\[([^\]|]+)\|([^\]]+)\]\]', lambda m: link(m, r), t)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: '<a href="%s"%s>%s</a>' % (m[2], '' if m[2].startswith('mailto') else ' target="_blank" rel="noopener"', m[1]), t)


def body(lines, r=''):
    """## 제목, - 목록, {{구도}}, ?질문|답 표시를 HTML로 바꾼다."""
    o, ul, faq = [], [], []
    def flush():
        if ul:
            o.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % x for x in ul)); ul.clear()
    for l in lines:
        if l.startswith('- '):
            t = rich(l[2:], r); m = re.match(r'([^:<]{1,22}): ', t)
            ul.append('<strong>%s</strong>: %s' % (m[1], t[m.end():]) if m else t); continue
        flush()
        if l.startswith('## '): o.append('<h2>%s</h2>' % rich(l[3:], r))
        elif l.startswith('{{'): o.append(comp_fig(l.strip('{}'), False))
        elif l.startswith('?'): faq.append(l[1:].split('|', 1))
        elif l == '[[CHECK]]': o.append(checklist())
        else: o.append('<p>%s</p>' % rich(l, r))
    flush()
    return '\n'.join(o), faq


TERM = sorted(GLOSS, key=len, reverse=True)


def terms(h, limit=9):
    """본문에 처음 나오는 용어를 눌러 볼 수 있게 바꾼다."""
    seen, out, skip = set(), [], 0
    for part in re.split(r'(<[^>]+>)', h):
        if part.startswith('<'):
            if re.match(r'<(a|h2|h3|button|summary|svg|figcaption|strong|b|option|script)\b', part): skip += 1
            elif re.match(r'</(a|h2|h3|button|summary|svg|figcaption|strong|b|option|script)>', part): skip -= 1
        elif not skip and len(seen) < limit:
            for t in TERM:
                if t in seen or len(seen) >= limit: continue
                m = re.search(r'(?<![가-힣A-Za-z])' + re.escape(t) + r'(?!하|되|동|한강|시장|각|효|률)', part)
                if m and '\0' not in part[max(0, m.start() - 1):m.end() + 1]:
                    seen.add(t); part = part[:m.start()] + '\0%d\0' % TERM.index(t) + part[m.end():]
            part = re.sub('\0(\\d+)\0', lambda m: '<button type="button" class="term" data-d="%s">%s</button>' % (e(GLOSS[TERM[int(m[1])]]), TERM[int(m[1])]), part)
        out.append(part)
    return ''.join(out)


def particle(w, a, b):
    """받침이 있으면 a, 없으면 b"""
    w = re.sub(r'[^가-힣0-9A-Za-z]', '', w)[-1]
    return a if ('가' <= w <= '힣' and (ord(w) - 0xAC00) % 28) or w in '013678lmnr' else b


def comp_fig(name, how=True):
    return '<figure class="comp">%s<figcaption><strong>%s 구도</strong>%s</figcaption></figure>' % (art.comp(name), art.LABEL[name], '<br>' + art.HOW[name] if how else '')


def faq_html(items, r=''):
    return ''.join('<details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (e(a), rich(b, r)) for a, b in items)


def faq_ld(items):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\[\[[^|\]]+\|([^\]]+)\]\]', r'\1', b)}} for a, b in items]}


# ---------- 사진 ----------
LIC = {'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/deed.ko'}


def lic_url(l):
    if l in LIC: return LIC[l]
    m = re.match(r'CC (BY(?:-SA)?) (\d\.\d)', l)
    return 'https://creativecommons.org/licenses/%s/%s/deed.ko' % (m[1].lower(), m[2])


def local(slug):
    """직접 넣은 사진(photos/)을 먼저 쓰고, 없으면 내려받아 둔 사진을 쓴다."""
    for k, d in ((True, 'photos/%s.jpg'), (False, 'assets/photos/%s.jpg')):
        if os.path.exists(os.path.join(ROOT, d % slug)): return k, d % slug
    return None, None


def src(slug, r, w):
    own, f = local(slug)
    if f:
        t = 'assets/photos/%s-s.jpg' % slug
        return r + (t if w <= 500 and not own and os.path.exists(os.path.join(ROOT, t)) else f)
    if slug in PHOTO:
        return 'https://commons.wikimedia.org/wiki/Special:FilePath/%s?width=%d' % (q(PHOTO[slug][1].replace(' ', '_')), w)
    return None


def thumb(s, r, lazy=True):
    u = src(s['slug'], r, 500)
    if not u:
        return art.comp(s['comps'][0]).replace('<svg ', '<svg class="spot-thumb" preserveAspectRatio="xMidYMid slice" ')
    return '<img class="spot-thumb" src="%s" alt="%s" width="480" height="320"%s decoding="async">' % (e(u), e(s['name']), ' loading="lazy"' if lazy else '')


def credit(slug, r=''):
    own, f = local(slug)
    if own:
        c = os.path.join(ROOT, 'photos/%s.txt' % slug)
        return '사진: ' + (e(open(c, encoding='utf-8').read().strip()) if os.path.exists(c) else '프레임 코리아')
    p = PHOTO[slug]
    return '사진: <a href="https://commons.wikimedia.org/wiki/File:%s" target="_blank" rel="noopener">%s</a>, <a href="%s" target="_blank" rel="noopener license">%s</a>%s' % (q(p[1].replace(' ', '_')), e(p[2]), lic_url(p[3]), p[3], ', 크기를 줄임' if f else '')


# ---------- 틀 ----------
NAV = [('category-nature', '자연'), ('category-city', '도시'), ('category-history', '역사·전통'), ('category-unique', '이색'), ('regions', '지역별'), ('guide', '촬영 가이드')]


def page(path, title, desc, main, ld=None, crumbs=(), ads=True, index=True, r=None, data=False, og=None, lead_nav='', og_type='website', date=None, extra=''):
    r = ('../' if '/' in path else '') if r is None else r
    url = SITE + ('' if path == 'index.html' else path)
    og = og or ('assets/og/index.jpg' if not index else None) or 'assets/og/%s.jpg' % os.path.basename(path)[:-5]
    key = digest(re.sub(r'\?v=\w+', '', main) + title + desc)
    old = DATES.get(path)
    if not old or old[0] != key: DATES[path] = [key, TODAY]
    mod = DATES[path][1]
    main = main.replace('%%DATE%%', mod)
    graph = [{'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc, 'inLanguage': 'ko-KR', 'dateModified': mod, 'isPartOf': {'@type': 'WebSite', 'name': '프레임 코리아', 'url': SITE}}]
    if crumbs:
        items = [('홈', 'index.html')] + list(crumbs)
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': SITE + ('' if u == 'index.html' else u or path)} for i, (n, u) in enumerate(items)]})
        nav = '<nav class="crumbs wrap" aria-label="현재 위치">' + '<span aria-hidden="true">›</span>'.join('<a href="%s%s">%s</a>' % (r, u, e(n)) if u else '<span aria-current="page">%s</span>' % e(n) for n, u in items) + '</nav>'
    else:
        nav = ''
    graph += ld or []
    ad = '''<script>(function(){var c=null;try{c=localStorage.getItem('frame-korea-cookie-consent')}catch(e){}if(c==='rejected')return;window.adsbygoogle=window.adsbygoogle||[];if(c!=='1')window.adsbygoogle.requestNonPersonalizedAds=1;var s=document.createElement('script');s.async=true;s.crossOrigin='anonymous';s.src='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=%s';document.head.appendChild(s)})();</script>\n''' % PUB if ads and index else ''
    cur = path[:-5]
    navs = ''.join('<a href="%s%s.html"%s>%s</a>' % (r, u, ' aria-current="page"' if cur == u or cur.startswith(u + '-') else '', n) for u, n in NAV)
    tabs = ''.join('<a href="%s%s.html"%s>%s%s</a>' % (r, u, ' aria-current="page"' if cur == u else '', ICON[i], n) for u, i, n in (('index', 'home', '홈'), ('find', 'search', '찾기'), ('map', 'map', '지도'), ('my', 'heart', '저장'), ('guide', 'book', '가이드')))
    h = f'''<!DOCTYPE html>
<html lang="ko" data-root="{r}" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{'index' if index else 'noindex'},follow,max-image-preview:large,max-snippet:-1">
<meta name="theme-color" content="#1B2A3D">
<meta name="naver-site-verification" content="{NAVER}" />
<meta name="google-adsense-account" content="{PUB}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="프레임 코리아">
<meta property="og:locale" content="ko_KR">
<meta property="og:image" content="{SITE}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}favicon.ico" sizes="32x32">
<link rel="icon" href="{r}assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}assets/icon-180.png">
<link rel="manifest" href="{r}manifest.webmanifest">
<link rel="preload" href="{r}assets/fonts/pretendard-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}style.css?v={digest(CSS)}">
<script>{asset('theme.js').strip()}</script>
{ad}<script type="application/ld+json">{json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')}</script>
</head>
<body{extra}>
<a class="skip" href="#main">본문 바로가기</a>
<div class="topbar"><div class="wrap topbar-inner"><nav class="topbar-links" aria-label="사이트 정보"><a href="{r}about.html">소개</a><a href="{r}privacy.html">개인정보처리방침</a><a href="{r}terms.html">이용약관</a><a href="{r}contact.html">문의</a></nav></div></div>
<header class="site-header"><div class="wrap header-inner">
<a class="logo" href="{r}index.html"><span class="logo-frame">FRAME</span>프레임 코리아</a>
<nav class="nav-cats" aria-label="카테고리">{navs}</nav>
<div class="head-tools"><a class="icon-btn" href="{r}find.html" aria-label="스팟 검색">{ICON['search']}</a><button type="button" class="icon-btn" data-act="big" aria-label="큰 글씨" aria-pressed="false">가+</button><button type="button" class="icon-btn" data-act="theme" aria-label="밝은 화면과 어두운 화면 바꾸기">{ICON['moon']}</button></div>
</div></header>
{nav}<main id="main">
{main}
</main>
<footer class="site-footer"><div class="wrap footer-inner">
<div class="footer-brand"><span class="logo-frame">FRAME</span>프레임 코리아</div>
<nav class="footer-links" aria-label="바로가기"><a href="{r}find.html">스팟 찾기</a><a href="{r}map.html">전체 지도</a><a href="{r}today.html">오늘 갈 만한 곳</a><a href="{r}calendar.html">월별 달력</a><a href="{r}courses.html">촬영 코스</a><a href="{r}compare.html">비교</a><a href="{r}glossary.html">사진 용어</a><a href="{r}credits.html">사진 출처</a><button type="button" data-act="cookie">쿠키 설정</button></nav>
<p class="footer-copy">© 2026 프레임 코리아. 사진 촬영 시 사유지·문화재 보호구역 안내를 반드시 확인하세요.</p>
</div></footer>
<nav class="tabbar" aria-label="주요 메뉴">{tabs}</nav>
<div id="cookie-banner" class="cookie-banner" role="region" aria-label="쿠키 선택"><p>광고에 쿠키를 써도 될까요? 거부하면 광고 코드를 불러오지 않으며, 사이트는 똑같이 쓸 수 있습니다. <a href="{r}privacy.html">자세히 보기</a></p><div><button type="button" id="cookie-reject">거부</button><button type="button" id="cookie-accept">동의</button></div></div>
{'<script src="%sassets/spots.js?v=%s"></script>' % (r, DATA_V) if data else ''}<script src="{r}script.js?v={digest(JS)}"></script>
</body>
</html>
'''
    OUT[path] = h
    PAGES.append(dict(path=path, index=index, mod=mod, title=title, desc=desc))


def head(h1, summary='', eyebrow='', cls=''):
    return '<section class="wrap section page-head %s">%s<h1>%s</h1>%s</section>' % (cls, '<p class="hero-eyebrow">%s</p>' % eyebrow if eyebrow else '', e(h1), '<p class="page-summary">%s</p>' % summary if summary else '')


def mon(ms):
    return '·'.join(str(m) for m in sorted(ms)) + '월'


def tm(t, sep='·'):
    return sep.join(TIMES[x] for x in t)


def card(s, r='', attrs=False, note=''):
    a = ''
    if attrs:
        x = ' '.join([s['name'], s['sub'], REGIONS[s['region']][0], CATS[s['cat']][0], s['city'], tm(s['times'], ' '), ' '.join(s['purposes']), ' '.join(art.LABEL[c] for c in s['comps']), ' '.join(p[0] + ' ' + p[2] for p in s['s']), KEYW.get(s['slug'], '')]).lower()
        a = ' data-r="%s" data-c="%s" data-t="%s" data-m="%s" data-l="%d" data-p="%s" data-la="%s" data-lo="%s" data-i="%d" data-x="%s"' % (s['region'], s['cat'], s['times'], ','.join(map(str, s['months'])), s['level'], ','.join(s['purposes']), s['lat'], s['lon'], S.index(s), e(x + ' ' + x.replace(' ', '')))
    return f'''<div class="spot-card {s['cat']}"{a}><a href="{r}spot/{s['slug']}.html">{thumb(s, r)}<h3>{e(s['name'])}</h3><p class="spot-line">{e(s['sub'])}</p><p class="spot-meta"><b>{CATS[s['cat']][0]}</b><span>{REGIONS[s['region']][0]}</span>{'<span class="dist">%s</span>' % note if note else '<span>%s</span>' % tm(s['times'])}</p></a><button type="button" class="save-btn" data-save="{s['slug']}" aria-label="{e(s['name'])} 저장" aria-pressed="false">{ICON['heart']}</button></div>'''


KEYW = {}
for s in S:
    k = ' '.join(s['i'] + [s['y']])
    KEYW[s['slug']] = ' '.join(w for w in ('벚꽃 유채 연꽃 단풍 은행 억새 갈대 동백 수국 매화 목련 핑크뮬리 물안개 눈 눈꽃 상고대 바다 산 강 호수 숲 골목 벽화 카페 케이블카 등대 다리 폭포 계곡 한옥 성곽 궁궐 절 풍차 분수').split() if (w in k and len(w) > 1))
grid = lambda l, r='': '<div class="spot-grid">%s</div>' % ''.join(card(s, r) for s in l)


def spotlist_ld(name, l):
    return {'@type': 'ItemList', 'name': name, 'numberOfItems': len(l), 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': s['name'], 'url': SITE + 'spot/%s.html' % s['slug']} for i, s in enumerate(l)]}


def ctable(l, r=''):
    return '<div class="table-wrap"><table><thead><tr><th scope="col">스팟</th><th scope="col">좋은 때</th><th scope="col">시간</th><th scope="col">걷기</th><th scope="col">어울리는 사람</th></tr></thead><tbody>%s</tbody></table></div>' % ''.join('<tr><th scope="row"><a href="%sspot/%s.html">%s</a></th><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (r, s['slug'], e(s['name']), mon(s['months']), tm(s['times']), LEVEL[s['level']], ', '.join(s['purposes'])) for s in l)


# ---------- 자료 파일 ----------
DATA = 'window.FRAME=' + json.dumps([dict(s=s['slug'], n=s['name'], u=s['sub'], c=s['cat'], cn=CATS[s['cat']][0], r=s['region'], rn=REGIONS[s['region']][0], la=s['lat'], lo=s['lon'], m=s['months'], t=s['times'], l=s['level'], p=s['purposes'], k=[art.LABEL[c] for c in s['comps']], i=i, h=thumb(s, '%R%')) for i, s in enumerate(S)], ensure_ascii=False, separators=(',', ':')) + ';'
DATA_V = digest(DATA)


# ---------- 스팟 ----------
def spot_page(s):
    r, b = '../', BASE.get('spot/%s.html' % s['slug'])
    cn, rn = CATS[s['cat']][0], REGIONS[s['region']][0]
    title = b['title'] if b else '%s 포토스팟·촬영 팁 | 프레임 코리아' % s['name']
    desc = '%s %s 포토스팟 %s. %s. 서는 자리 3곳, 빛의 방향, 휴대폰과 카메라 설정, 날짜별 해 시각까지 정리했습니다.' % (rn, cn, s['name'], s['sub'])
    u = src(s['slug'], r, 1280)
    if u:
        cap = PHOTO.get(s['slug'], [])
        note = e(cap[4]) + ' ' if len(cap) > 4 and not local(s['slug'])[0] else ''
        shot = '<figure class="shot"><img class="shot-img" data-alt="shot" src="%s" alt="%s" width="1280" height="853" fetchpriority="high"><figcaption>%s%s</figcaption></figure><template id="fallback-shot">%s</template>' % (e(u), e(s['name'] + ' 풍경'), note, credit(s['slug']), art.comp(s['comps'][0]))
    else:
        shot = '<figure class="shot">%s<figcaption>아직 쓸 수 있는 사진이 없어 추천 구도를 그림으로 보여 드립니다.</figcaption></figure>' % art.comp(s['comps'][0])
    km = 'https://map.kakao.com/link/to/%s,%s,%s' % (q(s['name'].replace(',', ' ')), s['lat'], s['lon'])
    places = ''.join('<li><h3>%s</h3><p>%s</p><p class="maplinks"><a href="https://map.naver.com/p/search/%s" target="_blank" rel="noopener">네이버 지도</a><a href="https://map.kakao.com/link/search/%s" target="_blank" rel="noopener">카카오맵</a></p></li>' % (e(a), rich(d, r), q(k), q(k)) for a, d, k in s['s'])
    rows = art.year(s['lat'], s['lon'])
    comp, sm, wt = art.compass(s['lat'], s['lon'])
    near = sorted((x for x in S if x is not s), key=lambda x: dist(s, x))[:3]
    alike = [x for x in sorted(S, key=lambda x: (-(len(set(x['months']) & set(s['months'])) + 2 * len(set(x['times']) & set(s['times']))), S.index(x))) if x['cat'] == s['cat'] and x is not s and x not in near][:3]
    village = '<div class="village"><p><strong>주민이 사는 곳입니다.</strong> 창문과 대문, 주민의 얼굴을 찍지 말고 작은 목소리로 다녀 주세요. 이른 아침과 저녁 방문은 피해 주세요. <a href="../guide-etiquette.html">마을에서 지킬 점</a></p></div>' if s['slug'] in VILLAGES else ''
    crs = [c for c in COURSES if any(x[0] == s['slug'] for x in c['stops'])]
    combo = 'category-%s-%s.html' % (s['cat'], s['region'])
    purposes = {'커플': '둘이 걷고 기대기 좋은 자리가 있어요', '가족': '아이와 어른이 함께 다니기 좋아요', '인물': '배경이 단순해 사람이 돋보여요', '풍경': '사람 없이 풍경만 담아도 좋아요', '혼자': '조용히 천천히 찍기 좋아요', '한복': '한복과 배경이 잘 어울려요', '반려동물': '함께 걷기 좋아요. 목줄과 출입 규칙은 확인하세요'}
    core = f'''
<section class="sec" data-card id="spots"><h2>어디에 설까요</h2><ol class="places">{places}</ol></section>
<section class="sec" data-card><h2>이렇게 담아요</h2><div class="comps">{''.join(comp_fig(c) for c in s['comps'][:2])}</div></section>
<section class="sec" data-card><h2>휴대폰과 카메라 설정</h2><div class="two"><div class="box"><h3>휴대폰</h3><p>{rich(s['t'][0], r)}</p></div><div class="box"><h3>카메라</h3><p>{rich(s['t'][1], r)}</p></div></div></section>
<section class="sec" data-card><h2>자주 하는 실패 두 가지</h2><div class="two">{''.join('<div class="box fix"><p><b class="no">%s</b>%s</p></div>' % (e(a), rich(x, r)) for a, x in s['f'])}</div></section>'''
    core = terms(core)
    intro = ''.join('<p>%s</p>' % rich(p, r) for p in s['i'])
    main = f'''<article class="wrap section narrow spot {s['cat']}">
<p class="spot-tags"><span class="frame-no">{s['no']}</span><a class="tag tag-cat" href="../category-{s['cat']}.html">{cn}</a><a class="tag" href="../region-{s['region']}.html">{rn}</a></p>
<h1>{e(s['name'])}</h1>
<p class="hero-sub">{e(s['sub'])}</p>
{shot}
<div class="today-box" data-lat="{s['lat']}" data-lon="{s['lon']}" aria-label="오늘의 해 시각" hidden></div>
<div class="acts"><a class="btn main" href="{km}" target="_blank" rel="noopener">길찾기</a><button type="button" class="btn" data-save="{s['slug']}" aria-pressed="false">가고 싶어요</button><button type="button" class="btn" data-been="{s['slug']}" aria-pressed="false">다녀왔어요</button><button type="button" class="btn" data-act="cards">촬영 카드</button><button type="button" class="btn" data-act="ics" data-name="{e(s['name'])}" data-slug="{s['slug']}" data-kind="{s['times'][0]}">일정에 추가</button><button type="button" class="btn" data-cmp="{s['slug']}" aria-pressed="false">비교에 담기</button><button type="button" class="btn" data-act="share">공유</button></div>
<div class="facts"><div><span>찍기 좋은 시간</span><b>{tm(s['times'], ', ')}</b></div><div><span>좋은 때</span><b>{mon(s['months'])}</b></div><div><span>걷기</span><b>{LEVEL[s['level']]}</b></div><div><span>추천 구도</span><b>{', '.join(art.LABEL[c] for c in s['comps'][:2])}</b></div></div>
{village}<div class="lead">{intro}</div>{core}
<section class="sec" data-card id="light"><h2>빛과 해의 방향</h2><p>{rich(s['l'], r)}</p>
<div class="calc" data-calc="{s['lat']},{s['lon']}"><label>찍을 날짜<input type="date"></label><div class="calc-out" style="flex:1 1 420px" aria-live="polite"></div></div>
<div class="sunrow">{comp}<div><p id="az-text">날짜를 고르면 그날 해가 뜨고 지는 방향이 빨간 선으로 나타납니다.</p><p>노란 쪽은 한 해 동안 해가 뜨는 범위, 붉은 쪽은 지는 범위입니다. 하지에는 {sm}도, 동지에는 {wt}도에서 해가 뜹니다. 찍으려는 방향과 해가 같은 쪽이면 역광, 반대쪽이면 순광입니다.</p></div></div></section>
<section class="sec"><h2>계절마다 달라지는 모습</h2><p>{rich(s['y'], r)}</p>{art.band(rows)}<p class="legend"><span><i style="background:#22304A"></i>밤</span><span><i style="background:#5B78AE"></i>푸른 하늘</span><span><i style="background:#F0B24D"></i>골든아워</span><span><i style="background:#DCE8EC"></i>낮</span></p><details><summary>월별 시각표 보기</summary>{art.table(rows)}<p>이곳의 위도와 경도로 계산한 값입니다. 산과 건물에 가리는 것은 반영하지 못했습니다. 계산 방법은 <a href="../guide-golden-hour.html">일출·일몰·골든아워 시각표</a>에 있습니다.</p></details></section>
<section class="sec" data-card><h2>찍기 전에 지킬 것</h2><p>{rich(s['r'], r)}</p><p><a href="../guide-permission.html">삼각대·드론·상업 촬영 규칙 더 보기</a></p></section>
<section class="sec"><h2>날씨가 안 좋을 때</h2><p>{rich(s['w'], r)}</p></section>
<section class="sec"><h2>이런 사진에 어울려요</h2><ul>{''.join('<li><strong>%s</strong>: %s</li>' % (p, purposes[p]) for p in s['purposes'])}</ul></section>
<section class="sec faq"><h2>자주 묻는 질문</h2>{faq_html(s['q'], r)}</section>
<section class="sec"><h2>공식 안내와 지도</h2><p>운영 시간, 요금, 쉬는 날은 바뀔 수 있으니 출발 전에 확인하세요.</p><p class="maplinks">{''.join('<a href="%s" target="_blank" rel="noopener">%s 누리집</a>' % (e(x), e(a)) for a, x in s['u'])}<a href="https://map.naver.com/p/search/{q(s['name'])}" target="_blank" rel="noopener">네이버 지도</a><a href="https://map.kakao.com/link/map/{q(s['name'].replace(',', ' '))},{s['lat']},{s['lon']}" target="_blank" rel="noopener">카카오맵</a><a href="https://www.google.com/maps/search/?api=1&amp;query={s['lat']},{s['lon']}" target="_blank" rel="noopener">구글 지도</a></p>{'<p>함께 도는 코스: %s</p>' % ', '.join('<a href="../courses.html#%s">%s</a>' % (c['id'], e(c['name'])) for c in crs) if crs else ''}</section>
<p class="stamp">이 글은 %%DATE%%에 마지막으로 고쳤습니다. {'<strong>직접 방문</strong>해 확인한 곳입니다.' if s['slug'] in VISITED else '공식 안내와 지도, 공개된 사진을 바탕으로 정리했으며 직접 방문해 확인한 곳은 아닙니다.'} 다른 점을 발견하면 <a href="../contact.html">알려 주세요</a>.</p>
</article>
<section class="wrap section related"><h2 class="section-title">가까운 포토스팟</h2><div class="spot-grid">{''.join(card(x, r, note='직선 %dkm' % max(1, round(dist(s, x)))) for x in near)}</div></section>
<section class="wrap section related"><h2 class="section-title">비슷한 분위기의 {cn} 스팟 <a class="more" href="../{combo}">{rn} {cn} 스팟</a></h2>{grid(alike, r)}</section>'''
    ld = [{'@type': 'TouristAttraction', 'name': s['name'], 'description': s['i'][0].replace('[[', '').replace(']]', ''), 'url': SITE + 'spot/%s.html' % s['slug'], 'touristType': '사진 촬영', 'geo': {'@type': 'GeoCoordinates', 'latitude': s['lat'], 'longitude': s['lon']}, 'address': {'@type': 'PostalAddress', 'addressRegion': rn, 'addressCountry': 'KR'}}, faq_ld(s['q'])]
    if u:
        ld[0]['image'] = u if u.startswith('http') else SITE + u[3:]
    page('spot/%s.html' % s['slug'], title, desc, main, ld, [(cn, 'category-%s.html' % s['cat']), (rn, 'region-%s.html' % s['region']), (s['name'], '')], og_type='article')


for s in S:
    spot_page(s)


# ---------- 지역, 테마 ----------
def fix(t, n):
    return re.sub(r'\d+곳', '%d곳' % n, t)


def chips(items):
    return '<div class="chips">%s</div>' % ''.join('<a class="chip%s" href="%s">%s</a>' % (' is-active' if a else '', u, n) for u, n, a in items)


def cl(id):
    return next(c for c in COURSES if c['id'] == id)


def courselinks(l):
    return '<div class="guide-grid">%s</div>' % ''.join('<a class="guide-card" href="courses.html#%s"><h3>%s</h3><p>%s</p></a>' % (c['id'], e(c['name']), ' → '.join(e(BY[x[0]]['name']) for x in c['stops'])) for c in l)


for rk, (rn, en, *_r) in REGIONS.items():
    p, l = 'region-%s.html' % rk, [s for s in S if s['region'] == rk]
    b = BASE[p]
    cnt = ', '.join('%s %d곳' % (CATS[c][0], sum(s['cat'] == c for s in l)) for c in CATS)
    cs = [c for c in COURSES if c['region'] == rk]
    main = head(b['h1'], '%s 지역의 포토스팟은 총 %d곳입니다. %s.' % (rn, len(l), cnt), en)
    main += '<section class="wrap section"><p class="lead">%s</p>%s%s</section>' % (e(AREA[rk]), chips([('category-%s-%s.html' % (c, rk), rn + ' ' + CATS[c][0], 0) for c in CATS if any(s['cat'] == c for s in l)]), grid(l))
    main += '<section class="wrap section"><h2 class="section-title">한눈에 비교</h2>%s</section>' % ctable(l)
    if cs: main += '<section class="wrap section"><h2 class="section-title">%s 촬영 코스</h2>%s</section>' % (rn, courselinks(cs))
    main += '<section class="wrap section"><h2 class="section-title">다른 지역</h2>%s</section>' % chips([('region-%s.html' % k, v[0], k == rk) for k, v in REGIONS.items()])
    page(p, fix(b['title'], len(l)), '%s 사진 명소 %d곳을 자연·도시·역사·이색으로 나누고 좋은 달과 시간, 걷는 정도를 표로 비교했습니다.' % (rn, len(l)), main, [spotlist_ld(b['h1'], l)], [('지역별', 'regions.html'), (rn, '')])

for ck, (cn, en, col, line) in CATS.items():
    p, l = 'category-%s.html' % ck, [s for s in S if s['cat'] == ck]
    b = BASE[p]
    main = head(b['h1'], line, en, ck) + '<section class="wrap section"><p class="lead">%s</p>%s</section>' % (e(AREA[ck]), chips([('#' + k, '%s %d' % (v[0], sum(s['region'] == k for s in l)), 0) for k, v in REGIONS.items()]))
    for rk, v in REGIONS.items():
        m = [s for s in l if s['region'] == rk]
        more = '<a class="more" href="category-%s-%s.html">비교해 보기</a>' % (ck, rk) if len(m) > 1 else ''
        main += '<section class="wrap section" id="%s"><h2 class="section-title">%s <span class="frame-no">%d곳</span>%s</h2>%s</section>' % (rk, v[0], len(m), more, grid(m))
    page(p, fix(b['title'], len(l)), '%s. 전국 %s 사진 명소 %d곳을 지역별로 나누고 좋은 때와 서는 자리를 정리했습니다.' % (line, cn, len(l)), main, [spotlist_ld(b['h1'], l)], [(cn, '')])
    for rk, v in REGIONS.items():
        p, m = 'category-%s-%s.html' % (ck, rk), [s for s in l if s['region'] == rk]
        b = BASE[p]
        names = ', '.join(s['name'] for s in m)
        others = [s for s in S if s['region'] == rk and s['cat'] != ck][:3]
        main = head(b['h1'], '%s 지역의 %s 포토스팟은 총 %d곳입니다: %s.' % (v[0], cn, len(m), e(names)), v[1] + ' · ' + en, ck)
        main += '<section class="wrap section"><p class="lead">%s</p>%s%s</section>' % (e(COMBO[rk + '-' + ck]), ctable(m), grid(m))
        if len(m) > 1:
            main += '<section class="wrap section prose narrow"><h2>스팟마다 서는 자리</h2>%s</section>' % ''.join('<p><strong><a href="spot/%s.html">%s</a></strong> %s. %s 걷기는 %s 정도입니다.</p>' % (s['slug'], e(s['name']), e(s['s'][0][0]), rich(s['s'][0][1]), LEVEL[s['level']]) for s in m)
            rainy = ''.join('<li><strong>%s</strong>: %s</li>' % (e(s['name']), rich(s['w'])) for s in m)
            main += '<section class="wrap section prose narrow"><h2>날씨가 흐리다면</h2><ul>%s</ul></section>' % rainy
        main += '<section class="wrap section"><h2 class="section-title">%s의 다른 스팟</h2>%s</section>' % (v[0], grid(others))
        main += '<section class="wrap section"><h2 class="section-title">다른 지역의 %s 스팟</h2>%s</section>' % (cn, chips([('category-%s-%s.html' % (ck, k), x[0], k == rk) for k, x in REGIONS.items()]))
        page(p, fix(b['title'], len(m)), '%s 지역 %s 포토스팟 %d곳: %s. 좋은 때와 서는 자리를 비교했습니다.' % (v[0], cn, len(m), names), main, [spotlist_ld(b['h1'], m)], [(cn, 'category-%s.html' % ck), (v[0], '')], index=len(m) > 1, og='assets/og/category-%s.jpg' % ck)

MAP = open(os.path.join(HERE, 'map.svg'), encoding='utf-8').read()
for rk, v in REGIONS.items():
    MAP = re.sub(r'%s 포토스팟 \d+곳' % v[0], '%s 포토스팟 %d곳' % (v[0], sum(s['region'] == rk for s in S)), MAP)
RLIST = '<nav class="region-list" aria-label="지역 목록">%s</nav>' % ''.join('<a class="region-row" data-region="%s" href="region-%s.html"><span class="rr-name">%s</span><span class="rr-eng">%s</span><span class="rr-count">%d곳</span></a>' % (k, k, v[0], v[1], sum(s['region'] == k for s in S)) for k, v in REGIONS.items())
MAPS = '<div class="map-layout">%s%s</div>' % (MAP, RLIST)
b = BASE['regions.html']
main = head(b['h1'], '서울, 인천·경기, 강원, 충청, 전라, 경상, 제주 7개 권역에 총 %d곳의 포토스팟을 정리했습니다.' % N, 'REGIONS') + '<section class="wrap section">%s<p style="margin-top:20px"><a class="btn main" href="map.html">모든 스팟을 지도에서 보기</a></p></section>' % MAPS
main += '<section class="wrap section prose narrow">%s</section>' % ''.join('<h2>%s</h2><p>%s <a href="region-%s.html">%s 스팟 보기</a></p>' % (v[0], e(AREA[k]), k, v[0]) for k, v in REGIONS.items())
page('regions.html', b['title'], fix(b['desc'], N), main, None, [('지역별', '')])


# ---------- 첫 화면 ----------
b = BASE['index.html']
film = ['suncheonman', 'gwangalli-haeundae', 'boseong-tea-fields', 'cheomseongdae', 'dumulmeori', 'udo-island', 'songdo-central-park', 'gungnamji', 'gamcheon-village', 'suwon-hwaseong', 'dodamsambong', 'hyeopjae-beach']
pick = ['gyeongbokgung', 'jeongdongjin', 'camellia-hill', 'yeosu-night-sea', 'deogyusan-hyangjeokbong', 'haeundae-beach']
hf = [('어떤 곳을 소개하나요?', '전국 7개 권역의 사진 명소 %d곳입니다. 스팟마다 서는 자리 세 곳과 구도, 빛의 방향, 휴대폰과 카메라 설정을 함께 적었습니다.' % N),
      ('휴대폰만으로도 찍을 수 있나요?', '네. 모든 스팟에 휴대폰 설정을 따로 적었습니다. 처음이라면 [[guide-smartphone|스마트폰으로 풍경 사진 잘 찍는 법]]부터 읽어 보세요.'),
      ('해돋이와 일몰 시각은 정확한가요?', '스팟의 위도와 경도로 계산하며 보통 몇 분 안에서 맞습니다. 산이나 건물에 가려지는 곳은 해가 늦게 보이고 일찍 사라집니다.'),
      ('저장한 스팟은 어디에 남나요?', '쓰고 있는 기기의 브라우저에만 남습니다. 회원가입이 없고 운영자에게 전송되지 않습니다. 브라우저 기록을 지우면 함께 사라집니다.')]
main = f'''<section class="hero"><img class="hero-photo" src="{e(src('gyeongbokgung', '', 1280))}" alt="" width="1280" height="853" fetchpriority="high"><div class="wrap hero-inner">
<p class="hero-eyebrow">PHOTO SPOT ARCHIVE — KOREA</p><h1>{b['h1']}</h1>
<p class="hero-sub">{fix(b['sub'], N)}</p>
<form class="search-box" action="find.html" role="search"><input type="search" name="q" placeholder="장소, 지역, 벚꽃, 야경" aria-label="포토스팟 검색"><button type="submit">찾기</button></form></div>
<p class="hero-credit">경복궁 경회루. {credit('gyeongbokgung')}</p></section>
<div class="wrap"><div class="intro" hidden><h2 class="section-title">처음이신가요? 30초 안내</h2><ol><li><a href="pick.html"><strong>어디로 갈까</strong></a>에서 세 가지 질문에 답하면 세 곳을 추천해 드려요.</li><li>마음에 드는 곳의 하트를 누르면 <strong>저장</strong>에 모여요. 저장한 곳은 인터넷이 없어도 열려요.</li><li>현장에서는 <strong>촬영 카드</strong>를 눌러 옆으로 넘기며 보세요.</li></ol><button type="button" class="btn" data-act="big" aria-pressed="false">큰 글씨로 보기</button> <button type="button" class="btn main" data-act="intro-close">알겠어요</button></div></div>
<section class="wrap section"><div class="quick"><a href="pick.html"><b>어디로 갈까</b><span>질문 세 개로 추천받기</span></a><a href="today.html"><b>오늘 갈 만한 곳</b><span>날짜와 해 시각에 맞춰</span></a><a href="map.html"><b>전체 지도</b><span>{N}곳을 한눈에</span></a><a href="calendar.html"><b>월별 달력</b><span>벚꽃부터 상고대까지</span></a></div></section>
<div class="film" tabindex="0" role="region" aria-label="포토스팟 사진"><div class="film-row">{''.join('<a href="spot/%s.html"><img src="%s" alt="" width="220" height="148" loading="lazy">%s</a>' % (x, e(src(x, '', 500)), e(BY[x]['name'])) for x in film if src(x, '', 500))}</div></div>
<section class="wrap section"><h2 class="section-title"><span class="frame-no">No. 01</span> 카테고리로 찾기</h2><div class="cat-grid">{''.join('<a class="cat-card %s" href="category-%s.html"><span class="cat-eng">%s</span><h3>%s</h3><p>%s</p></a>' % (k, k, v[1], v[0], v[3]) for k, v in CATS.items())}</div></section>
<section class="wrap section"><h2 class="section-title"><span class="frame-no">No. 02</span> 지역으로 찾기</h2><p class="page-summary" style="margin-bottom:16px">지도에서 지역을 누르거나 목록에서 고르세요.</p>{MAPS}</section>
<section class="wrap section"><h2 class="section-title"><span class="frame-no">No. 03</span> <span id="home-now-title">지금 주목할 스팟</span><a class="more" href="today.html">날짜 바꿔 보기</a></h2><div class="spot-grid" id="home-now">{''.join(card(BY[x]) for x in pick)}</div></section>
<section class="wrap section"><h2 class="section-title"><span class="frame-no">No. 04</span> 하루 코스<a class="more" href="courses.html">코스 {len(COURSES)}개 모두 보기</a></h2>{courselinks([cl('seoul-day'), cl('east-coast-2days'), cl('jeju-west-day')])}</section>
<section class="wrap section"><h2 class="section-title"><span class="frame-no">No. 05</span> 처음 배우는 촬영<a class="more" href="guide.html">가이드 모두 보기</a></h2><div class="guide-grid">{''.join('<a class="guide-card" href="%s.html"><h3>%s</h3><p>%s</p></a>' % (g, e(GTITLE[g]), e(GDESC[g])) for g in ('guide-smartphone', 'guide-composition', 'guide-sunrise', 'guide-night'))}</div></section>
<section class="wrap section narrow faq"><h2 class="section-title">자주 묻는 질문</h2>{faq_html(hf)}</section>'''
page('index.html', fix(b['title'], N), '전국 7개 권역 %d곳의 사진 명소를 자연·도시·역사·이색 테마와 지역별로 정리했습니다. 서는 자리, 빛의 방향, 설정과 해 시각까지 한눈에.' % N, main, [{'@type': 'WebSite', 'name': '프레임 코리아', 'url': SITE, 'potentialAction': {'@type': 'SearchAction', 'target': SITE + 'find.html?q={search_term_string}', 'query-input': 'required name=search_term_string'}}, faq_ld(hf)], data=True, og='assets/og/index.jpg')


# ---------- 찾기, 지도, 오늘, 추천, 비교, 저장 ----------
def frow(label, k, items):
    return '<div class="f-row"><b>%s</b>%s</div>' % (label, ''.join('<button type="button" class="chip" data-k="%s" data-v="%s" aria-pressed="false">%s</button>' % (k, v, n) for v, n in items))


main = head('스팟 찾기', '이름, 지역, 꽃 이름으로 찾거나 조건을 겹쳐서 골라 보세요.', 'FIND') + f'''<section class="wrap section" id="find"><div class="filters"><form class="search-box" role="search"><input type="search" id="q" name="q" placeholder="예: 부산 야경, 벚꽃, 한옥" aria-label="검색어"><button type="submit">찾기</button></form>
{frow('지역', 'r', [(k, v[0]) for k, v in REGIONS.items()])}{frow('테마', 'c', [(k, v[0]) for k, v in CATS.items()])}{frow('시간', 't', list(TIMES.items()))}{frow('달', 'm', [(m, '%d월' % m) for m in range(1, 13)])}{frow('사람', 'p', [(x, x) for x in ('혼자', '커플', '가족', '인물', '풍경', '한복', '반려동물')])}{frow('걷기', 'l', list(LEVEL.items()))}</div>
<div class="result-bar"><b id="count" aria-live="polite">{N}곳</b><button type="button" class="btn" id="near">내 위치에서 가까운 순</button><label>정렬 <select id="sort" class="btn"><option value="no">기본</option><option value="name">이름순</option><option value="easy">걷기 쉬운 순</option><option value="near">가까운 순</option></select></label><button type="button" class="btn" data-reset>조건 지우기</button></div>
<div class="empty" id="none" hidden><p>조건에 맞는 곳이 없어요. 달이나 시간을 하나 빼 보세요.</p><button type="button" class="btn" data-reset>조건 지우기</button></div>
<div class="spot-grid" id="results">{''.join(card(s, attrs=True) for s in S)}</div></section>'''
page('find.html', '포토스팟 찾기 | 프레임 코리아', '포토스팟 %d곳을 지역, 테마, 시간, 달, 함께 가는 사람, 걷는 정도로 겹쳐서 찾고 내 위치에서 가까운 순으로 볼 수 있습니다.' % N, main, [spotlist_ld('포토스팟 %d곳' % N, S)], [('스팟 찾기', '')], ads=False)

px = lambda s: (30.3 + (s['lon'] - 126.145) * 80.6, 8 + (38.615 - s['lat']) * 99.9)
plain = re.sub(r'<a class="(map-region[^"]*)" href="[^"]*" data-region="[^"]*"><title>[^<]*</title>', r'<g class="\1">', MAP).replace('</a>', '</g>')
pins = ''.join('<g class="pin %s" data-pin="%s" data-x="%.2f" data-y="%.2f" transform="translate(%.2f %.2f)" tabindex="0" role="button" aria-label="%s"><title>%s</title><circle r="11" fill-opacity="0" stroke="none" style="fill:transparent;stroke:none"/><circle r="5.5" stroke-width="1.4"/></g>' % (s['cat'], s['slug'], *px(s), *px(s), e(s['name']), e(s['name'])) for s in S)
mp = re.sub(r'role="img" aria-label="[^"]*"', 'role="group" aria-label="포토스팟 %d곳 지도"' % N, plain).replace('</svg>', pins + '</svg>')
main = head('전체 지도', '점을 누르면 스팟이 나옵니다. 지역을 고르면 그 지역이 크게 보입니다.', 'MAP') + f'''<section class="wrap section" id="pinmap"><div class="filters">{frow('지역', 'r', [('', '전국')] + [(k, v[0]) for k, v in REGIONS.items()])}{frow('테마', 'c', [('', '전체')] + [(k, v[0]) for k, v in CATS.items()])}</div>
<div class="pinmap"><div class="pinmap-box">{mp}</div><div class="pin-panel"><p><b id="pin-count" aria-live="polite">{N}곳</b> 표시 중</p><div id="pin-panel"><div class="empty"><p>지도에서 점을 눌러 보세요.</p></div></div></div></div></section>
<section class="wrap section"><h2 class="section-title">목록으로 보기</h2>{''.join('<details><summary>%s</summary><ul>%s</ul></details>' % (v[0], ''.join('<li><a href="spot/%s.html"><u>%s</u></a> %s</li>' % (s['slug'], e(s['name']), e(s['sub'])) for s in S if s['region'] == k)) for k, v in REGIONS.items())}</section>'''
page('map.html', '포토스팟 전체 지도 | 프레임 코리아', '전국 포토스팟 %d곳을 한 장의 지도에서 보고 지역과 테마로 골라 볼 수 있습니다.' % N, main, None, [('전체 지도', '')], ads=False, data=True)

main = head('오늘 갈 만한 곳', '고른 날짜에 제철인 스팟을 해돋이부터 야경까지 시간 순서로 보여 드립니다. 시각은 스팟마다 따로 계산합니다.', 'TODAY') + '<section class="wrap section"><div class="calc"><label>날짜<input type="date" id="t-date"></label><label>지역<select id="t-region"><option value="">전국</option>%s</select></label></div><div id="today"></div><noscript><p>이 화면은 자바스크립트가 필요합니다. <a href="calendar.html">월별 달력</a>을 이용해 주세요.</p></noscript></section>' % ''.join('<option value="%s">%s</option>' % (k, v[0]) for k, v in REGIONS.items())
page('today.html', '오늘 갈 만한 포토스팟 | 프레임 코리아', '날짜와 지역을 고르면 그날 제철인 포토스팟을 해돋이, 낮, 노을, 야경 시각과 함께 보여 줍니다.', main, None, [('오늘 갈 만한 곳', '')], ads=False, index=False, data=True)
main = head('어디로 갈까', '질문 세 개에 답하면 지금 가기 좋은 세 곳을 골라 드립니다.', 'PICK') + '<section class="wrap section quiz" id="quiz" aria-live="polite"><noscript><p>이 화면은 자바스크립트가 필요합니다. <a href="find.html">스팟 찾기</a>를 이용해 주세요.</p></noscript></section>'
page('pick.html', '어디로 갈까: 포토스팟 추천 | 프레임 코리아', '누구와, 언제, 얼마나 걸을지 세 가지만 고르면 어울리는 포토스팟 세 곳을 추천합니다.', main, None, [('어디로 갈까', '')], ads=False, index=False, data=True)
main = head('스팟 비교', '두세 곳을 나란히 놓고 좋은 때와 시간, 걷는 정도를 비교하세요.', 'COMPARE') + '<section class="wrap section" id="compare"></section>'
page('compare.html', '포토스팟 비교 | 프레임 코리아', '포토스팟 두세 곳의 좋은 달, 시간, 난이도, 오늘의 해 시각을 나란히 비교합니다.', main, None, [('스팟 비교', '')], ads=False, index=False, data=True, extra=' data-compare', og='assets/og/index.jpg')
main = head('내 스팟', '저장한 곳과 다녀온 곳은 이 기기에만 남습니다.', 'MY') + '<section class="wrap section"><div class="acts"><button type="button" class="btn main" data-install hidden>앱처럼 설치하기</button><button type="button" class="btn" data-act="big" aria-pressed="false">큰 글씨</button><button type="button" class="btn" data-act="theme">밝은 화면 / 어두운 화면</button><a class="btn" href="guide-checklist.html">출사 체크리스트</a></div><details><summary>휴대폰 첫 화면에 두는 방법</summary><ul><li>아이폰 사파리: 아래의 공유 버튼을 누르고 \'홈 화면에 추가\'를 고릅니다.</li><li>안드로이드 크롬: 오른쪽 위 점 세 개를 누르고 \'홈 화면에 추가\'나 \'앱 설치\'를 고릅니다.</li></ul></details><div id="mine"></div></section>'
page('my.html', '내 스팟 | 프레임 코리아', '저장한 포토스팟과 다녀온 곳을 모아 봅니다.', main, None, [('내 스팟', '')], ads=False, index=False, data=True, og='assets/og/index.jpg')

# ---------- 달력, 코스, 용어, 출처 ----------
main = head('월별 촬영 달력', '달마다 무엇을 찍으면 좋은지, 어디로 가면 좋은지 모았습니다. 꽃과 단풍은 해마다 며칠씩 달라집니다.', 'CALENDAR') + '<section class="wrap section">'
for m, t, d in MONTHS:
    m = int(m); l = [s for s in S if m in s['months']]
    sr = art.year(37.5665, 126.978)[m - 1]
    l.sort(key=lambda s: (len(s['months']), S.index(s)))
    main += '<div class="month" data-month="%d" id="m%d"><b>%d월</b><div><h2>%s</h2><p>%s</p><p class="spot-meta" style="margin:0 0 10px">서울 15일 기준 해돋이 %s, 일몰 %s</p><div class="chips">%s</div><p><a class="more" href="find.html?m=%d">%d월 스팟 %d곳 모두 보기</a></p></div></div>' % (m, m, m, e(t), e(d), art.hm(sr['rise']), art.hm(sr['set']), ''.join('<a class="chip" href="spot/%s.html">%s</a>' % (s['slug'], e(s['name'])) for s in l[:9]), m, m, len(l))
page('calendar.html', '월별 촬영 달력: 벚꽃부터 상고대까지 | 프레임 코리아', '1월 눈과 상고대, 4월 벚꽃과 유채, 7월 연꽃, 10월 단풍까지 달마다 찍기 좋은 풍경과 포토스팟을 정리했습니다.', main + '</section>', None, [('월별 촬영 달력', '')])

main = head('촬영 코스 %d개' % len(COURSES), '빛이 좋은 시각에 맞춰 순서를 짠 하루와 1박 2일 일정입니다. 이동 시간은 교통에 따라 달라지니 지도에서 한 번 더 확인하세요.', 'COURSES') + '<section class="wrap section">' + chips([('#' + c['id'], c['name'].split(':')[0], 0) for c in COURSES])
for c in COURSES:
    t = [BY[x[0]] for x in c['stops']]
    way = 'https://www.google.com/maps/dir/' + '/'.join('%s,%s' % (s['lat'], s['lon']) for s in t)
    main += '<article class="course" id="%s"><h2>%s</h2><p class="spot-meta" style="margin:0"><b>%s</b><span>%s</span><span>%s</span><span>직선 거리 합계 약 %dkm</span></p><ol>%s</ol><p style="margin:14px 0 0"><a class="btn" href="%s" target="_blank" rel="noopener">지도에서 순서대로 보기</a></p></article>' % (c['id'], e(c['name']), c['days'], c['move'], c['when'], round(sum(dist(a, z) for a, z in zip(t, t[1:]))), ''.join('<li><span class="when">%s</span><div><a href="spot/%s.html">%s</a><p>%s</p></div></li>' % (w, k, e(BY[k]['name']), e(d)) for k, w, d in c['stops']), way)
page('courses.html', '포토스팟 촬영 코스 %d개 | 프레임 코리아' % len(COURSES), '서울, 인천, 강릉·속초, 보성·순천·여수, 경주·포항, 부산, 제주를 빛이 좋은 시각에 맞춰 도는 하루와 1박 2일 촬영 코스입니다.', main + '</section>', None, [('촬영 코스', '')])

main = head('사진 용어', '스팟 설명에 나오는 말 %d개를 쉽게 풀었습니다. 본문에서 점선이 그어진 말을 눌러도 볼 수 있습니다.' % len(GLOSS), 'GLOSSARY') + '<section class="wrap section narrow"><dl class="gloss">%s</dl></section>' % ''.join('<dt>%s</dt><dd>%s</dd>' % (e(k), e(v)) for k, v in sorted(GLOSS.items()))
page('glossary.html', '사진 용어 %d개 쉬운 풀이 | 프레임 코리아' % len(GLOSS), '골든아워, 소실점, 순광과 역광, 조리개, 상고대처럼 출사에서 자주 만나는 말을 한두 문장으로 풀었습니다.', main, [{'@type': 'DefinedTermSet', 'name': '사진 용어', 'hasDefinedTerm': [{'@type': 'DefinedTerm', 'name': k, 'description': v} for k, v in GLOSS.items()]}], [('사진 용어', '')])

main = head('사진 출처', '사진을 자유롭게 쓸 수 있게 공개해 준 분들께 감사드립니다. 사진은 화면에 맞게 크기를 줄이거나 가장자리를 잘라 보여 줄 수 있습니다.', 'CREDITS') + '<section class="wrap section"><div class="table-wrap"><table><thead><tr><th>스팟</th><th>출처와 이용 조건</th></tr></thead><tbody>%s</tbody></table></div></section>' % ''.join('<tr><th scope="row"><a href="spot/%s.html">%s</a></th><td>%s</td></tr>' % (s['slug'], e(s['name']), credit(s['slug'])) for s in S if src(s['slug'], '', 500))
page('credits.html', '사진 출처 | 프레임 코리아', '프레임 코리아에 실린 사진의 저작자와 이용 조건을 모았습니다.', main, None, [('사진 출처', '')], ads=False, index=False)


# ---------- 가이드 ----------
def checklist():
    it = [l.split('|') for l in read('checklist.txt').split('\n') if l]
    return '<h2>출발 전 %d가지</h2><p id="check-left" aria-live="polite"></p><ul class="check">%s</ul><p><button type="button" class="btn" id="check-reset">모두 지우고 다시</button></p>' % (len(it), ''.join('<li><label><input type="checkbox" value="%s"><span><strong>%s</strong><br>%s</span></label></li>' % (a, e(b), e(c)) for a, b, c in it))


GORDER = ['guide-smartphone', 'guide-composition', 'guide-camera', 'guide-golden-hour', 'guide-sunrise', 'guide-night', 'guide-portrait', 'guide-hanbok', 'guide-flowers', 'guide-snow', 'guide-rain', 'guide-tide', 'guide-time', 'guide-seasons', 'guide-editing', 'guide-permission', 'guide-etiquette', 'guide-checklist']
assert set(GORDER) == set(GTITLE), set(GTITLE) ^ set(GORDER)
gcards = lambda l: '<div class="guide-grid">%s</div>' % ''.join('<a class="guide-card" href="%s.html"><h3>%s</h3><p>%s</p></a>' % (g, e(GTITLE[g]), e(GDESC[g])) for g in l)


def guide(g, title, desc, inner, faq, summary=None):
    i = GORDER.index(g)
    more = [GORDER[(i + k) % len(GORDER)] for k in (1, 2, 3, 4)]
    main = head(GTITLE[g], e(summary or desc), 'PHOTO GUIDE') + '<article class="wrap section narrow prose">%s%s<p class="stamp">%%%%DATE%%%% 수정</p></article>' % (inner, '<h2>자주 묻는 질문</h2>' + faq_html(faq) if faq else '')
    main += '<section class="wrap section"><h2 class="section-title">다른 촬영 가이드<a class="more" href="guide.html">모두 보기</a></h2>%s</section>' % gcards(more)
    art_ld = {'@type': 'Article', 'headline': GTITLE[g], 'description': desc, 'inLanguage': 'ko-KR', 'dateModified': '%%', 'author': {'@type': 'Organization', 'name': '프레임 코리아', 'url': SITE + 'about.html'}, 'publisher': {'@type': 'Organization', 'name': '프레임 코리아', 'url': SITE}}
    art_ld.pop('dateModified')
    page(g + '.html', title, desc, main, [art_ld] + ([faq_ld(faq)] if faq else []), [('촬영 가이드', 'guide.html'), (GTITLE[g], '')], og_type='article')


for g, v in NEWG.items():
    t, f = body(v['body'])
    guide(g, v['title'] + ' | 프레임 코리아', v['desc'], terms(t, 6) if g not in ('guide-camera', 'guide-composition') else t, f)
for g in ('guide-night', 'guide-etiquette', 'guide-checklist'):
    t, f = body(OLDG[g]); b = BASE[g + '.html']
    if g == 'guide-night':
        t += '<h2>이 사이트의 야경 스팟</h2>' + grid([s for s in S if 'N' in s['times']])
    guide(g, b['title'], b['desc'] if g != 'guide-checklist' else '해 시각, 날씨, 쉬는 날, 촬영 규칙까지 출사 전에 확인할 12가지를 눌러서 표시하는 목록으로 정리했습니다.', t, f)

b = BASE['guide-golden-hour.html']
opts = ''.join('<optgroup label="대표 도시">%s</optgroup>' % ''.join('<option value="%s,%s">%s (%s)</option>' % (v[2], v[3], v[0], v[4]) for v in REGIONS.values())) + ''.join('<optgroup label="%s">%s</optgroup>' % (v[0], ''.join('<option value="%s,%s">%s</option>' % (s['lat'], s['lon'], e(s['name'])) for s in S if s['region'] == k)) for k, v in REGIONS.items())
t = '<p>사진의 분위기는 거의 해의 높이로 결정됩니다. 해가 막 뜨거나 지기 직전에는 빛이 낮고 따뜻해서 풍경이 부드럽게 보이고, 한낮에는 그림자가 짧고 대비가 강해집니다. 날짜와 장소를 고르면 그날의 시각을 바로 계산해 드립니다.</p>'
t += '<h2>날짜별 계산기</h2><div data-calc="x"><div class="calc"><label>날짜<input type="date"></label><label>장소<select>%s</select></label></div><div class="calc-out" aria-live="polite"></div></div>' % opts
t += body(['## 용어 설명', '- 골든아워: 해의 높이가 6도보다 낮아 빛이 따뜻하고 부드러운 시간입니다. 아침에는 해돋이부터 \'아침 골든아워 끝\'까지, 저녁에는 \'저녁 골든아워 시작\'부터 일몰까지입니다.', '- 박명 끝(야경 시작): 해가 지고 지평선 아래 6도까지 내려간 시각입니다. 이 무렵까지 하늘에 푸른빛이 남아 야경의 배경색이 가장 좋습니다.', '## 이렇게 활용하세요', '- 해돋이 사진은 해 뜨기 40분 전에 도착해 하늘이 물드는 과정부터 담습니다.', '- 노을 사진은 저녁 골든아워 시작 시각에 도착해 일몰 후 20분까지 머무릅니다.', '- 야경은 일몰이 아니라 야경 시작 시각을 기준으로 삼으세요. 도시 조명과 하늘색이 함께 남아 있습니다.', '## 계산 방법과 한계', '미국 해양대기청(NOAA)이 공개한 태양 위치 근사식에 장소의 위도와 경도를 넣어 한국 표준시로 계산합니다. 표는 매월 15일 기준이며 연도에 따른 차이는 1~2분입니다. 산이나 건물에 가려지는 지형, 구름은 반영하지 못합니다. 산악 지역은 해가 표보다 늦게 보이고 일찍 사라집니다.'])[0]
for k, v in REGIONS.items():
    rows = art.year(v[2], v[3])
    t += '<h2 id="%s">%s <small>%s 기준</small></h2>%s<details><summary>%s 시각표 숫자로 보기</summary>%s</details>' % (k, v[0], v[4], art.band(rows), v[0], art.table(rows))
guide('guide-golden-hour', b['title'], '날짜와 장소를 고르면 해돋이, 골든아워, 일몰, 야경 시작 시각을 계산해 줍니다. 전국 7개 권역의 월별 시각표도 함께 보세요.', t, [('골든아워는 하루에 몇 분인가요?', '한국에서는 아침과 저녁에 각각 35분에서 40분쯤입니다. 하지와 동지 무렵에 조금 길어집니다.'), ('표보다 해가 늦게 떠요.', '표는 앞이 트인 평지를 기준으로 합니다. 동쪽에 산이 있으면 산 높이에 따라 몇 분에서 한 시간 가까이 늦게 보일 수 있습니다.')])

b = BASE['guide-time.html']
TT = {'S': ('일출·새벽', '해가 뜨기 40분 전에는 자리를 잡아야 하늘이 붉게 물드는 순간부터 담을 수 있습니다. 가장 추운 시간이니 겉옷을 챙기세요.'), 'M': ('오전', '사람이 적고 빛이 부드러운 시간입니다. 골목과 마을은 주민의 아침을 방해하지 않도록 9시가 지나서 들어가세요.'), 'A': ('오후', '바다색과 꽃 색이 가장 밝은 시간입니다. 얼굴에 그늘이 지기 쉬우니 인물은 건물이나 나무 그늘에서 찍으세요.'), 'E': ('노을·일몰', '일몰 1시간 전부터 일몰 후 20분 사이가 노을을 담기 좋은 구간입니다.'), 'N': ('야경', '하늘에 푸른빛이 남은 30분이 야경의 절정입니다. 완전히 어두워진 뒤보다 색이 풍부합니다.')}
t = '<p>각 스팟의 추천 시간대를 기준으로 나누었습니다. 한 스팟이 여러 시간대에 속할 수 있습니다. 오늘의 시각은 <a href="today.html">오늘 갈 만한 곳</a>에서, 다른 날은 <a href="guide-golden-hour.html">시각표</a>에서 확인하세요.</p>'
for k, (n, d) in TT.items():
    l = [s for s in S if k in s['times']]
    t += '<h2>%s <small>%d곳</small></h2><p>%s</p>%s' % (n, len(l), d, ctable(l) if len(l) > 24 else grid(l))
sm = ', '.join('%s %d곳' % (TT[k][0], sum(k in s['times'] for s in S)) for k in TT)
guide('guide-time', b['title'], '포토스팟을 %s으로 나누어 시간대별로 정리했습니다.' % sm, t, [('하루에 여러 시간대를 찍고 싶어요.', '한 지역에서 오전 스팟과 노을 스팟을 하나씩 고르세요. [[courses|촬영 코스]]에 빛에 맞춘 순서를 짜 두었습니다.')])
b = BASE['guide-seasons.html']
SS = [('봄', (3, 4, 5), '동백의 끝과 벚꽃, 유채꽃, 새로 돋는 차밭이 이어지는 때입니다. 꽃의 절정은 짧으니 소식을 보고 떠나세요.'), ('여름', (6, 7, 8), '수국과 연꽃, 짙은 숲과 바다가 주인공입니다. 한낮은 피하고 이른 아침과 저녁을 노리세요.'), ('가을', (9, 10, 11), '단풍, 갈대, 은행나무와 물안개까지 가장 바쁜 계절입니다. 주말에는 유명한 곳이 매우 붐빕니다.'), ('겨울', (12, 1, 2), '눈과 상고대, 동백, 맑은 야경의 계절입니다. 해가 짧아 하루에 해돋이와 노을을 모두 담을 수 있습니다.')]
t = '<p>스팟마다 적어 둔 좋은 달을 기준으로 나누었습니다. 두 계절에 걸친 곳은 더 많은 달이 겹치는 쪽에 넣었습니다. 달마다 자세히 보려면 <a href="calendar.html">월별 촬영 달력</a>을, 꽃은 <a href="guide-flowers.html">월별 꽃 사진</a>을 보세요.</p>'
grp = {n: [] for n, *_ in SS}
for s in S:
    grp[max(SS, key=lambda x: len(set(x[1]) & set(s['months'])))[0]].append(s)
for n, m, d in SS:
    t += '<h2>%s <small>%d곳</small></h2><p>%s</p>%s' % (n, len(grp[n]), d, grid(grp[n]))
guide('guide-seasons', b['title'], ' '.join(['봄 %d곳, 여름 %d곳, 가을 %d곳, 겨울 %d곳을' % tuple(len(grp[x[0]]) for x in SS), '좋은 달에 맞춰 나누고 계절마다 달라지는 풍경을 정리했습니다.']), t, [])

b = BASE['guide.html']
main = head(b['h1'], '장비보다 시간과 자리가 사진을 바꿉니다. 처음이라면 맨 앞의 세 편부터 읽어 보세요.', 'PHOTO GUIDE') + ''.join('<section class="wrap section"><h2 class="section-title">%s</h2>%s</section>' % (n, gcards(l)) for n, l in (('처음 시작하기', GORDER[:3]), ('빛과 시간', ['guide-golden-hour', 'guide-sunrise', 'guide-night', 'guide-time']), ('사람과 계절', ['guide-portrait', 'guide-hanbok', 'guide-flowers', 'guide-snow', 'guide-seasons']), ('날씨와 물', ['guide-rain', 'guide-tide']), ('준비와 마무리', ['guide-checklist', 'guide-permission', 'guide-etiquette', 'guide-editing']))) + '<section class="wrap section"><h2 class="section-title">함께 쓰는 도구</h2><div class="guide-grid"><a class="guide-card" href="courses.html"><h3>촬영 코스</h3><p>빛에 맞춰 순서를 짠 일정 %d개</p></a><a class="guide-card" href="calendar.html"><h3>월별 촬영 달력</h3><p>달마다 찍기 좋은 풍경과 스팟</p></a><a class="guide-card" href="glossary.html"><h3>사진 용어</h3><p>어려운 말 %d개 쉬운 풀이</p></a></div></section>' % (len(COURSES), len(GLOSS))
page('guide.html', b['title'], '스마트폰과 카메라 기초부터 구도, 노을, 야경, 꽃, 눈, 비 오는 날, 허가와 매너까지 촬영 가이드 %d편을 모았습니다.' % len(GORDER), main, None, [('촬영 가이드', '')])

# ---------- 안내 문서 ----------
for k in ('about', 'contact', 'privacy', 'terms'):
    b = BASE[k + '.html']
    t, _ = body([l.replace('{N}', str(N)).replace('{C}', str(len(COURSES))).replace('{G}', str(len(GORDER))) for l in LEGAL[k]])
    d = {'about': '프레임 코리아가 어떤 기준으로 포토스팟을 고르고, 정보를 어떻게 정리하며, 오류를 어떻게 바로잡는지 안내합니다.', 'privacy': '프레임 코리아의 쿠키 사용, Google 애드센스 광고, 기기에 저장되는 정보와 위치 정보에 관한 개인정보처리방침입니다.', 'terms': '프레임 코리아의 정보 이용, 이용자의 책임, 글과 사진의 저작권에 관한 이용약관입니다.'}.get(k, b['desc'])
    page(k + '.html', b['title'], d, head(b['h1']) + '<article class="wrap section narrow prose" style="padding-top:0">%s<p class="stamp">최종 수정일: %%%%DATE%%%%</p></article>' % t, None, [(b['h1'], '')], ads=False, og='assets/og/index.jpg')
b = BASE['404.html']
main = '<section class="wrap section page-head"><p class="hero-eyebrow">404</p><h1>%s</h1><p class="page-summary">주소가 바뀌었거나 없는 페이지입니다. 찾으시는 장소를 검색해 보세요.</p><form class="search-box" action="/find.html" role="search"><input type="search" name="q" placeholder="장소, 지역, 벚꽃, 야경" aria-label="포토스팟 검색"><button type="submit">찾기</button></form></section><section class="wrap section"><h2 class="section-title">많이 찾는 스팟</h2>%s</section>' % (b['h1'], grid([BY[x] for x in pick], '/'))
page('404.html', b['title'], b['desc'] or '요청한 페이지를 찾을 수 없습니다.', main, ads=False, index=False, r='/', og='assets/og/index.jpg')
page('offline.html', '인터넷 연결 없음 | 프레임 코리아', '인터넷에 연결되지 않았을 때 보이는 화면입니다.', head('인터넷에 연결되지 않았어요', '저장한 스팟과 한 번 연 페이지는 지금도 볼 수 있습니다.') + '<section class="wrap section"><a class="btn main" href="/my.html">저장한 스팟 보기</a></section>', ads=False, index=False, r='/', og='assets/og/index.jpg')


# ---------- 쓰기 ----------
def write(path, t):
    f = os.path.join(ROOT, path); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(t)


for p, h in OUT.items(): write(p, h)
write('assets/spots.js', DATA); write('style.css', open(os.path.join(HERE, 'static/fonts.css')).read() + CSS if os.path.exists(os.path.join(HERE, 'static/fonts.css')) else CSS); write('script.js', JS)
core = ['/', '/index.html', '/find.html', '/map.html', '/my.html', '/today.html', '/pick.html', '/guide.html', '/guide-checklist.html', '/offline.html', '/style.css?v=' + digest(CSS), '/script.js?v=' + digest(JS), '/assets/spots.js?v=' + DATA_V, '/assets/fonts/pretendard-400.woff2', '/assets/fonts/pretendard-700.woff2', '/assets/fonts/serif-700.woff2']
write('sw.js', asset('sw.js').replace('__V__', digest(''.join(OUT.values()) + CSS + JS + DATA)).replace('__CORE__', json.dumps(core)).replace("'offline.html'", "'/offline.html'"))
write('manifest.webmanifest', json.dumps({'name': '프레임 코리아', 'short_name': '프레임 코리아', 'description': '대한민국 포토스팟 %d곳' % N, 'lang': 'ko', 'start_url': '/index.html', 'scope': '/', 'display': 'standalone', 'background_color': '#F6F3EC', 'theme_color': '#1B2A3D', 'icons': [{'src': '/assets/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/assets/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}, {'src': '/assets/icon-mask.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}], 'shortcuts': [{'name': '오늘 갈 만한 곳', 'url': '/today.html'}, {'name': '저장한 스팟', 'url': '/my.html'}]}, ensure_ascii=False, indent=1))
idx = [p for p in PAGES if p['index']]
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join('<url><loc>%s%s</loc><lastmod>%s</lastmod></url>' % (SITE, '' if p['path'] == 'index.html' else p['path'], p['mod']) for p in sorted(idx, key=lambda p: (p['path'] != 'index.html', p['path']))) + '\n</urlset>\n')
write('llms.txt', '# 프레임 코리아\n\n> 대한민국 포토스팟 %d곳의 서는 자리, 구도, 빛의 방향, 촬영 설정, 해 시각을 정리한 한국어 사이트\n\n## 포토스팟\n%s\n\n## 촬영 가이드\n%s\n\n## 도구\n- [월별 촬영 달력](%scalendar.html)\n- [촬영 코스](%scourses.html)\n- [사진 용어](%sglossary.html)\n- [소개와 편집 방침](%sabout.html)\n' % (N, '\n'.join('- [%s](%sspot/%s.html): %s %s. %s' % (s['name'], SITE, s['slug'], REGIONS[s['region']][0], CATS[s['cat']][0], s['sub']) for s in S), '\n'.join('- [%s](%s%s.html): %s' % (GTITLE[g], SITE, g, GDESC[g]) for g in GORDER), SITE, SITE, SITE, SITE))
json.dump(DATES, open(DATES_FILE, 'w'), indent=0, sort_keys=True)
og = [dict(id=s['slug'], t=s['name'], sub=s['sub'], tag='%s · %s' % (REGIONS[s['region']][0], CATS[s['cat']][0]), col=CATS[s['cat']][2], img=local(s['slug'])[1], art=art.comp(s['comps'][0])) for s in S]
for p in idx:
    k = p['path'][:-5]
    if '/' in k or re.match(r'category-\w+-', k) or k in ('about', 'contact', 'privacy', 'terms'): continue
    t = '전국 포토스팟 %d곳' % N if k == 'index' else p['title'].split(' | ')[0].split(' — ')[0]
    og.append(dict(id=k, t=t, sub='필름 한 컷에 담는 대한민국 포토스팟', tag='촬영 가이드' if k.startswith('guide') else '포토스팟', col=CATS[k[9:]][2] if k.startswith('category') else '#9A5D1C', img=local({'region-seoul': 'gyeongbokgung', 'region-jeju': 'seongsan-ilchulbong', 'region-jeolla': 'suncheonman', 'region-gangwon': 'seoraksan', 'region-gyeongsang': 'gwangalli-haeundae', 'region-chungcheong': 'dodamsambong', 'region-incheon-gyeonggi': 'dumulmeori', 'category-nature': 'boseong-tea-fields', 'category-city': 'songdo-central-park', 'category-history': 'hahoe-village', 'category-unique': 'gamcheon-village', 'index': 'gyeongbokgung', 'guide-night': 'yeosu-night-sea', 'guide-flowers': 'gungnamji', 'guide-snow': 'deogyusan-hyangjeokbong', 'guide-hanbok': 'jeonju-hanok', 'guide-tide': 'suncheonman'}.get(k, 'none'))[1], art=art.comp('삼분할')))
json.dump(og, open(os.path.join(HERE, 'og.json'), 'w'), ensure_ascii=False)
miss = {l for l in LINKS if l not in OUT}
assert not miss, miss
print('페이지', len(OUT), '색인', len(idx), '빈 사진', [s['slug'] for s in S if not src(s['slug'], '', 500)])

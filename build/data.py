"""글 파일(build/content)을 읽어 파이썬 자료로 바꾼다."""
import glob, json, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.join(HERE, 'content')
BASE = json.load(open(os.path.join(HERE, 'base.json'), encoding='utf-8'))

REGIONS = {
    'seoul': ('서울', 'SEOUL', 37.5665, 126.978, '서울'),
    'incheon-gyeonggi': ('인천·경기', 'INCHEON · GYEONGGI', 37.2636, 127.0286, '수원'),
    'gangwon': ('강원', 'GANGWON', 37.7519, 128.8761, '강릉'),
    'chungcheong': ('충청', 'CHUNGCHEONG', 36.3504, 127.3845, '대전'),
    'jeolla': ('전라', 'JEOLLA', 35.8242, 127.148, '전주'),
    'gyeongsang': ('경상', 'GYEONGSANG', 35.8714, 128.6014, '대구'),
    'jeju': ('제주', 'JEJU', 33.4996, 126.5312, '제주'),
}
CATS = {
    'nature': ('자연', 'NATURE', '#3F6C4F', '산, 바다, 숲, 계절이 그려내는 풍경'),
    'city': ('도시', 'CITY', '#33547A', '스카이라인과 야경, 사람이 만든 풍경'),
    'history': ('역사·전통', 'HERITAGE', '#8A4B32', '고궁, 성곽, 전통마을이 품은 정취'),
    'unique': ('이색', 'UNIQUE', '#B5732B', '벽화마을, 레트로 거리, 테마 공간'),
}
TIMES = {'S': '해돋이', 'M': '오전', 'A': '오후', 'E': '노을', 'N': '야경'}
LEVEL = {1: '쉬움', 2: '보통', 3: '많이 걸음'}
SUBS = {
    'abai-village': '갯배를 타고 건너는 실향민의 바닷가 골목',
    'odongdo': '동백 숲과 절벽을 걷는 여수의 섬',
    'haeundae-beach': '모래사장과 고층 건물이 만나는 해돋이 해변',
    'yeongildae-beach': '바다 위 누각과 불빛이 마주 보는 해변',
    'cheomseongdae': '고분과 옛 천문대가 이어지는 경주의 저녁',
}
VILLAGES = {'ihwa-mural-village', 'gamcheon-village', 'dongpirang-village', 'suamgol',
            'gunsan-railway-village', 'hahoe-village', 'oeam-village', 'seongeup-folk-village',
            'abai-village', 'jeonju-hanok', 'ikseondong'}


def read(name):
    return open(os.path.join(C, name), encoding='utf-8').read()


def load_spots():
    spots, cur = [], None
    for path in sorted(glob.glob(os.path.join(C, 'spots', '*.txt'))):
        for n, line in enumerate(open(path, encoding='utf-8'), 1):
            line = line.rstrip('\n')
            if not line.strip():
                continue
            if line.startswith('@'):
                cur = {'slug': line[1:].strip(), 'u': [], 'i': [], 's': [], 'f': [], 'q': []}
                spots.append(cur)
                continue
            k, v = line[0], line[2:].strip()
            assert line[1] == ':', (path, n, line[:40])
            if k == 'm':
                p = v.split('|')
                assert len(p) == 11, (path, n, len(p))
                cur.update(name=p[0], cat=p[1], region=p[2], city=p[3], lat=float(p[4]), lon=float(p[5]),
                           months=[int(x) for x in p[6].split(',')], times=p[7].replace(',', ''), level=int(p[8]),
                           purposes=p[9].split(','), comps=p[10].split(','))
                assert cur['cat'] in CATS and cur['region'] in REGIONS, (path, n)
            elif k in 'usfq':
                p = v.split('|')
                assert len(p) == {'u': 2, 's': 3, 'f': 2, 'q': 2}[k], (path, n, k, len(p))
                cur[k].append(p)
            elif k == 'i':
                cur['i'].append(v)
            elif k == 't':
                p = v.split('|')
                assert len(p) == 2, (path, n)
                cur['t'] = p
            elif k in 'lyrw':
                cur[k] = v
            else:
                raise SystemExit((path, n, k))
    new = 60
    for s in spots:
        b = BASE.get('spot/%s.html' % s['slug'])
        if b:
            s['no'] = b['no']; s['sub'] = b['sub']; s['old'] = True
        else:
            new += 1
            s['no'] = 'No. %03d' % new; s['sub'] = SUBS[s['slug']]; s['old'] = False
        for k in ('t', 'l', 'y', 'r', 'w'):
            assert k in s, (s['slug'], k)
        assert len(s['i']) >= 1 and len(s['s']) == 3 and len(s['f']) == 2 and len(s['q']) == 3, s['slug']
    return sorted(spots, key=lambda s: s['no'])


def blocks(text):
    """@ 로 시작하는 묶음을 (머리글, 줄 목록)으로 나눈다."""
    out = []
    for line in text.split('\n'):
        if line.startswith('@'):
            out.append((line[1:].split('|'), []))
        elif out and line.strip():
            out[-1][1].append(line)
    return out


def pairs(name):
    return dict(l.split('|', 1) for l in read(name).split('\n') if l.strip())


def dist(a, b):
    r = math.radians
    h = math.sin(r(b['lat'] - a['lat']) / 2) ** 2 + math.cos(r(a['lat'])) * math.cos(r(b['lat'])) * math.sin(r(b['lon'] - a['lon']) / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


if __name__ == '__main__':
    S = load_spots()
    print(len(S), sorted({c for s in S for c in s['comps']}), sorted({p for s in S for p in s['purposes']}), {s['city'] for s in S})
    for s in S:
        n = sum(len(x) for x in s['i'] + [s['l'], s['y'], s['r'], s['w']] + s['t']) + sum(len(a) + len(b) for g in 'sfq' for a, b, *_ in s[g])
        s['n'] = n
    print('min', min((s['n'], s['slug']) for s in S), 'avg', sum(s['n'] for s in S) / 65)
    from collections import Counter
    print(Counter((s['cat'], s['region']) for s in S)); print([s['slug'] for s in S if not s['old']])
    b = {k[5:-5] for k in BASE if k.startswith('spot/')}
    print('missing', b - {s['slug'] for s in S}, [(s['slug'], s['name'], BASE['spot/%s.html' % s['slug']]['h1']) for s in S if s['old'] and s['name'] != BASE['spot/%s.html' % s['slug']]['h1']])
    print(sorted({tuple(u) for s in S for u in s['u']}))

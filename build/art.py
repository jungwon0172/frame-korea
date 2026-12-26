"""구도 그림, 해 방향 그림, 빛 띠 그림."""
import math, datetime

SKY, HILL, INK, SUN, PER = '#CFDDE3', '#8FA79A', '#1B2A3D', '#E8A93B', '#9A5D1C'


def comp(name, label=True):
    grid = '<g stroke="#fff" stroke-opacity=".75" stroke-dasharray="4 4"><path d="M107 0V200M213 0V200M0 67H320M0 133H320"/></g>'
    man = lambda x, y, h, c=PER: '<g fill="%s"><circle cx="%s" cy="%s" r="%s"/><rect x="%s" y="%s" width="%s" height="%s" rx="%s"/></g>' % (c, x, y - h * .86, h * .13, x - h * .13, y - h * .7, h * .26, h * .7, h * .08)
    d = {
        '소실점': '<path d="M0 0H320V104H0Z" fill="%s"/><path d="M0 104H320V200H0Z" fill="%s"/><path d="M156 104H164L262 200H58Z" fill="#EDE6D6"/><g fill="#3F6C4F"><path d="M0 0L150 98V108L0 176Z"/><path d="M320 0L170 98V108L320 176Z"/></g>%s<circle cx="160" cy="104" r="5" fill="#C0392B"/><g stroke="#C0392B" stroke-dasharray="5 4" fill="none"><path d="M58 200L160 104L262 200M0 0L160 104L320 0"/></g>' % (SKY, HILL, man(160, 148, 34)),
        '반영': '<path d="M0 0H320V100H0Z" fill="{s}"/><path d="M0 100H320V200H0Z" fill="#A9C0CC"/><path d="M40 100V60H80V38H120V72H160V24H200V64H240V48H280V100Z" fill="{i}"/><path d="M40 100V140H80V162H120V128H160V176H200V136H240V152H280V100Z" fill="{i}" opacity=".45"/><path d="M0 100H320" stroke="#C0392B" stroke-width="2" stroke-dasharray="6 4"/><path d="M30 128H90M200 150H290M110 182H190" stroke="#fff" stroke-opacity=".6" stroke-width="2"/>'.format(s=SKY, i=INK),
        '실루엣': '<path d="M0 0H320V200H0Z" fill="#F0C27B"/><path d="M0 0H320V70H0Z" fill="#D98C5F"/><circle cx="214" cy="126" r="26" fill="#FFF1C9"/><path d="M0 156Q80 140 160 156T320 152V200H0Z" fill="{i}"/>{m}<path d="M118 100L100 78M122 100L142 80" stroke="{i}" stroke-width="7" stroke-linecap="round"/>'.format(i=INK, m=man(120, 156, 72, INK)),
        '낮은앵글': '<path d="M0 0H320V200H0Z" fill="{s}"/><path d="M0 142Q160 120 320 142V200H0Z" fill="#7FA36F"/>{m}<g fill="#E4A7B4">{f}</g><path d="M14 196L150 60" stroke="#C0392B" stroke-width="2" stroke-dasharray="6 4"/><rect x="4" y="180" width="26" height="16" rx="3" fill="{i}"/>'.format(s=SKY, i=INK, m=man(196, 140, 90), f=''.join('<circle cx="%d" cy="%d" r="%d"/>' % p for p in [(58, 172, 17), (98, 186, 14), (140, 176, 11), (262, 184, 18), (300, 166, 13), (222, 190, 12)])),
        '하이앵글': '<path d="M0 0H320V200H0Z" fill="#D9CDB6"/><g stroke="{i}" stroke-opacity=".35">{r}</g><path d="M0 150Q120 120 170 90T320 30" fill="none" stroke="#EDE6D6" stroke-width="20"/><circle cx="176" cy="86" r="6" fill="{p}"/><circle cx="194" cy="76" r="6" fill="#C0392B"/>'.format(i=INK, p=PER, r=''.join('<g transform="translate(%d %d) rotate(-14)"><rect width="52" height="34" fill="%s"/><path d="M0 17H52"/></g>' % (x, y, c) for x, y, c in [(12, 30, '#6E7F8D'), (76, 16, '#8A4B32'), (140, 10, '#6E7F8D'), (40, 78, '#8A4B32'), (206, 116, '#6E7F8D'), (140, 146, '#8A4B32'), (262, 92, '#8A4B32'), (62, 164, '#6E7F8D'), (220, 172, '#6E7F8D')])),
        '프레임': '<path d="M0 0H320V200H0Z" fill="{i}"/><path d="M74 24H246V178H74Z" fill="{s}"/><path d="M74 120L130 80L176 110L212 92L246 112V178H74Z" fill="{h}"/>{m}<path d="M74 24H246V178H74Z" fill="none" stroke="#C0392B" stroke-width="2" stroke-dasharray="6 4"/>'.format(i=INK, s=SKY, h=HILL, m=man(160, 178, 56)),
        '대칭': '<path d="M0 0H320V200H0Z" fill="{s}"/><path d="M0 160H320V200H0Z" fill="#D9CDB6"/><path d="M60 72Q160 22 260 72L272 82H48Z" fill="{i}"/><path d="M72 82H248V160H72Z" fill="#B0563C"/><path d="M138 100H182V160H138Z" fill="{i}"/><path d="M92 100H118V136H92ZM202 100H228V136H202Z" fill="#EDE6D6"/><path d="M160 0V200" stroke="#C0392B" stroke-width="2" stroke-dasharray="6 4"/>'.format(s=SKY, i=INK),
        '삼분할': '<path d="M0 0H320V133H0Z" fill="{s}"/><path d="M0 133H320V200H0Z" fill="{h}"/><circle cx="107" cy="67" r="15" fill="{u}"/>{m}{g}<circle cx="213" cy="133" r="5" fill="#C0392B"/>'.format(s=SKY, h=HILL, u=SUN, m=man(213, 152, 62), g=grid),
    }[name]
    return '<svg viewBox="0 0 320 200" role="img" aria-label="%s 구도 그림">%s</svg>' % (LABEL[name], d)


LABEL = {'소실점': '소실점', '반영': '반영', '실루엣': '실루엣', '낮은앵글': '낮은 앵글', '하이앵글': '하이 앵글', '프레임': '프레임', '대칭': '대칭', '삼분할': '삼분할'}
HOW = {
    '소실점': '나란한 선이 멀리서 만나는 점을 화면 가운데나 3분의 1 자리에 두세요. 카메라를 낮추면 선이 길어집니다.',
    '반영': '수면 가까이 카메라를 낮추고 물과 땅의 경계를 화면 가운데에 맞추세요. 바람이 없을수록 또렷합니다.',
    '실루엣': '밝은 하늘을 눌러 밝기를 정하면 앞의 물체가 검게 남습니다. 팔과 다리 사이에 틈을 두세요.',
    '낮은앵글': '무릎 아래로 카메라를 내려 위를 봅니다. 꽃이나 바닥이 앞을 채우고 뒤의 사람은 가려집니다.',
    '하이앵글': '높은 곳에서 내려다보며 하늘을 줄이세요. 지붕과 길의 무늬가 화면을 채웁니다.',
    '프레임': '문이나 창, 가지를 화면 둘레에 두르세요. 초점은 안쪽 풍경에 맞춥니다.',
    '대칭': '가운데 선에 정확히 서서 좌우 여백을 똑같이 맞추세요. 격자선을 켜면 쉽습니다.',
    '삼분할': '수평선과 주인공을 3분의 1 선 위에 놓으세요. 바라보는 쪽에 빈 공간을 더 남깁니다.',
}


def sun(date, lat, lon):
    r = math.pi / 180
    n = (date - datetime.date(date.year, 1, 1)).days + 1
    g = 2 * math.pi / 365 * (n - 1)
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    d = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    noon = 720 - 4 * lon - eq + 540
    ha = lambda a: math.degrees(math.acos((math.sin(a * r) - math.sin(lat * r) * math.sin(d)) / (math.cos(lat * r) * math.cos(d)))) * 4
    return dict(dawn=noon - ha(-6), rise=noon - ha(-.833), gm=noon - ha(6), ge=noon + ha(6), set=noon + ha(-.833), dusk=noon + ha(-6),
                az=math.degrees(math.acos(math.sin(d) / math.cos(lat * r))))


def hm(m):
    m = int(m + .5)
    return '%02d:%02d' % (m // 60, m % 60)


def year(lat, lon):
    return [sun(datetime.date(2026, m, 15), lat, lon) for m in range(1, 13)]


def compass(lat, lon):
    pt = lambda a, r: (110 + r * math.sin(math.radians(a)), 110 - r * math.cos(math.radians(a)))
    s, w = (sun(datetime.date(2026, m, 21), lat, lon)['az'] for m in (6, 12))
    def wedge(a, b, c):
        p, q = pt(a, 78), pt(b, 78)
        return '<path d="M110 110L%.1f %.1fA78 78 0 0 1 %.1f %.1fZ" fill="%s" opacity=".55"/>' % (*p, *q, c)
    o = '<svg id="compass-now" class="compass" viewBox="0 0 220 220" role="img" aria-label="해가 뜨고 지는 방향 그림"><circle cx="110" cy="110" r="78" fill="none" stroke="var(--line)" stroke-width="2"/>'
    o += wedge(s, w, '#F2C376') + wedge(360 - w, 360 - s, '#D98C5F')
    for a, t in ((0, '북'), (90, '동'), (180, '남'), (270, '서')):
        x, y = pt(a, 98); o += '<text x="%.0f" y="%.0f" text-anchor="middle">%s</text>' % (x, y + 4, t)
    o += '<g stroke="#C0392B" stroke-width="3" stroke-linecap="round"><line data-now="r" x1="110" y1="110" x2="110" y2="110"/><line data-now="s" x1="110" y1="110" x2="110" y2="110"/></g><circle cx="110" cy="110" r="5" fill="var(--ink)"/></svg>'
    return o, round(s), round(w)


def band(rows):
    """달마다 새벽 4시부터 밤 9시까지의 빛을 색으로 보여 준다."""
    x = lambda m: 34 + (max(240, min(1260, m)) - 240) / 1020 * 560
    o = '<svg class="band" viewBox="0 0 600 236" role="img" aria-label="달마다 해돋이, 골든아워, 낮, 일몰, 야경 시간을 색으로 나타낸 띠">'
    for h in range(4, 22, 2):
        o += '<text x="%.0f" y="12" text-anchor="middle">%d시</text>' % (min(586, max(44, x(h * 60))), h)
    for i, s in enumerate(rows):
        y = 20 + i * 18
        o += '<text x="28" y="%d" text-anchor="end">%d월</text>' % (y + 12, i + 1)
        for a, b, c in ((240, s['dawn'], '#22304A'), (s['dawn'], s['rise'], '#5B78AE'), (s['rise'], s['gm'], '#F0B24D'), (s['gm'], s['ge'], '#DCE8EC'), (s['ge'], s['set'], '#F0B24D'), (s['set'], s['dusk'], '#5B78AE'), (s['dusk'], 1260, '#22304A')):
            if x(b) > x(a):
                o += '<rect x="%.1f" y="%d" width="%.1f" height="15" fill="%s"/>' % (x(a), y, x(b) - x(a), c)
    return o + '</svg>'


def table(rows):
    o = '<div class="table-wrap"><table class="sun-table"><thead><tr><th scope="col">월(15일 기준)</th><th scope="col">일출</th><th scope="col">아침 골든아워 끝</th><th scope="col">저녁 골든아워 시작</th><th scope="col">일몰</th><th scope="col">박명 끝(야경 시작)</th></tr></thead><tbody>'
    for i, s in enumerate(rows):
        o += '<tr><th scope="row">%d월</th>%s</tr>' % (i + 1, ''.join('<td>%s</td>' % hm(s[k]) for k in ('rise', 'gm', 'ge', 'set', 'dusk')))
    return o + '</tbody></table></div>'


if __name__ == '__main__':
    print([hm(r['rise']) + '/' + hm(r['set']) for r in year(37.5665, 126.978)], sun(datetime.date(2026, 6, 21), 37.5, 127)['az'])

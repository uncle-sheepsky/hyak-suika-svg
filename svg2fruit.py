# svg2fruit.py — SVG 과일에서 수학적 형태 추출: path → 절대 큐빅 베지어 → 단위 정규화 JSON.
# 의존성 0(표준 라이브러리만). 산출 = 순수 수치 데이터(캔버스 Path2D 재생용).
# 소스: svg/noto_*.svg = Noto Emoji(Apache 2.0) · svg/own_*.svg = 자작 플랫 SVG. 상세 = NOTICE.md
#
# 실행:  python svg2fruit.py           → fruit_vec.json 재생성
import re, json, sys, os, xml.etree.ElementTree as ET

SVG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'svg')

# 과일명 → 소스 SVG. 티어 순서는 렌더러(TIER_FRUIT)가 정하며 이 표는 이름↔파일 대응만 담당.
SOURCES = [
    ('watermelon',      'noto_watermelon.svg'),        # 슬라이스 수박(티어 미사용 · 참조용)
    ('strawberry',      'noto_strawberry.svg'),
    ('cherry',          'noto_cherry.svg'),
    ('grape',           'noto_grape.svg'),
    ('tangerine',       'noto_tangerine.svg'),
    ('apple',           'noto_apple.svg'),
    ('pear',            'noto_pear.svg'),
    ('pineapple',       'noto_pineapple.svg'),
    ('melon',           'noto_melon.svg'),
    ('persimmon',       'own_persimmon.svg'),          # 자작(유니코드 이모지 없음)
    ('peach',           'own_peach.svg'),              # 자작(Noto=radialGradient → 초록 누수)
    ('watermelonwhole', 'own_watermelonwhole.svg'),    # 자작(이모지 세트가 전부 슬라이스)
]

NS = {'svg': 'http://www.w3.org/2000/svg'}
TOK = re.compile(r'[MmCcSsLlHhVvQqTtAaZz]|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?')


def parse_d(d):
    """path d → 절대 큐빅 세그먼트 리스트 [[x0,y0, c1x,c1y, c2x,c2y, x1,y1]...] (서브패스별)."""
    toks = TOK.findall(d); i = 0
    x = y = sx = sy = 0.0; px = py = None  # 이전 제어점(S/T 반사용)
    subs = []; cur = None; cmd = None
    def num():
        nonlocal i; v = float(toks[i]); i += 1; return v
    while i < len(toks):
        t = toks[i]
        if t.isalpha(): cmd = t; i += 1
        rel = cmd.islower(); C = cmd.upper()
        if C == 'M':
            nx, ny = num(), num()
            if rel: nx += x; ny += y
            x, y = nx, ny; sx, sy = x, y
            cur = {'start': [x, y], 'segs': []}; subs.append(cur); px = py = None
            cmd = 'l' if rel else 'L'  # 후속 좌표쌍 = 암시적 lineto
        elif C == 'L':
            nx, ny = num(), num()
            if rel: nx += x; ny += y
            cur['segs'].append([x, y, x + (nx - x) / 3, y + (ny - y) / 3, nx - (nx - x) / 3, ny - (ny - y) / 3, nx, ny])
            x, y = nx, ny; px = py = None
        elif C == 'H':
            nx = num(); nx = nx + x if rel else nx
            cur['segs'].append([x, y, x + (nx - x) / 3, y, nx - (nx - x) / 3, y, nx, y]); x = nx; px = py = None
        elif C == 'V':
            ny = num(); ny = ny + y if rel else ny
            cur['segs'].append([x, y, x, y + (ny - y) / 3, x, ny - (ny - y) / 3, x, ny]); y = ny; px = py = None
        elif C == 'C':
            c1x, c1y, c2x, c2y, nx, ny = (num() for _ in range(6))
            if rel: c1x += x; c1y += y; c2x += x; c2y += y; nx += x; ny += y
            cur['segs'].append([x, y, c1x, c1y, c2x, c2y, nx, ny])
            px, py = c2x, c2y; x, y = nx, ny
        elif C == 'S':
            c2x, c2y, nx, ny = (num() for _ in range(4))
            if rel: c2x += x; c2y += y; nx += x; ny += y
            c1x = 2 * x - px if px is not None else x; c1y = 2 * y - py if py is not None else y
            cur['segs'].append([x, y, c1x, c1y, c2x, c2y, nx, ny])
            px, py = c2x, c2y; x, y = nx, ny
        elif C == 'Q':
            qx, qy, nx, ny = (num() for _ in range(4))
            if rel: qx += x; qy += y; nx += x; ny += y
            cur['segs'].append([x, y, x + 2 / 3 * (qx - x), y + 2 / 3 * (qy - y), nx + 2 / 3 * (qx - nx), ny + 2 / 3 * (qy - ny), nx, ny])
            px, py = qx, qy; x, y = nx, ny
        elif C == 'T':
            nx, ny = num(), num()
            if rel: nx += x; ny += y
            qx = 2 * x - px if px is not None else x; qy = 2 * y - py if py is not None else y
            cur['segs'].append([x, y, x + 2 / 3 * (qx - x), y + 2 / 3 * (qy - y), nx + 2 / 3 * (qx - nx), ny + 2 / 3 * (qy - ny), nx, ny])
            px, py = qx, qy; x, y = nx, ny
        elif C == 'A':  # 호 → 직선 근사(이모지에 드묾, 경고)
            _rx, _ry, _rot, _laf, _sf, nx, ny = (num() for _ in range(7))
            if rel: nx += x; ny += y
            print(f'  [warn] Arc→line 근사', file=sys.stderr)
            cur['segs'].append([x, y, x + (nx - x) / 3, y + (ny - y) / 3, nx - (nx - x) / 3, ny - (ny - y) / 3, nx, ny])
            x, y = nx, ny; px = py = None
        elif C == 'Z':
            if (x, y) != (sx, sy):
                cur['segs'].append([x, y, x + (sx - x) / 3, y + (sy - y) / 3, sx - (sx - x) / 3, sy - (sy - y) / 3, sx, sy])
            x, y = sx, sy; px = py = None; i += 0
        else:
            i += 1
    return subs


def extract(svg_path):
    root = ET.parse(svg_path).getroot()
    vb = [float(v) for v in root.get('viewBox', '0 0 128 128').split()]
    cx, cy = vb[0] + vb[2] / 2, vb[1] + vb[3] / 2
    R = max(vb[2], vb[3]) / 2
    # gradient id → 대표 solid 색(첫 불투명 stop): url(#id) fill 해결(그라디언트 미지원 → 근사)
    grad = {}
    for el in root.iter():
        if el.tag.split('}')[-1] in ('linearGradient', 'radialGradient'):
            gid = el.get('id')
            for st in el.iter():
                if st.tag.split('}')[-1] == 'stop':
                    sty = dict(p.split(':') for p in (st.get('style') or '').split(';') if ':' in p)
                    col = st.get('stop-color') or sty.get('stop-color')
                    op = st.get('stop-opacity') or sty.get('stop-opacity') or '1'
                    if col and float(op) > 0.5 and gid not in grad: grad[gid] = col
    layers = []
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        fill = el.get('fill') or (dict(p.split(':') for p in (el.get('style') or '').split(';') if ':' in p).get('fill'))
        if fill and fill.startswith('url(') :   # 그라디언트 → 대표 stop색
            gid = fill[fill.find('#') + 1:fill.rfind(')')].rstrip(') ')
            fill = grad.get(gid, '#cccccc')
        if tag == 'path' and el.get('d'):
            # path 요소 = 1레이어(서브패스 그룹 유지 = nonzero 구멍 보존). 정규화: 중심→원점, R→1(y-down 캔버스계).
            subs_n = []
            for sub in parse_d(el.get('d')):
                segs = [[round((v - (cx if j % 2 == 0 else cy)) / R, 4) for j, v in enumerate(s)] for s in sub['segs']]
                if segs: subs_n.append(segs)
            if subs_n: layers.append({'fill': fill or '#000', 'subs': subs_n})
        elif tag in ('circle', 'ellipse'):
            ex = float(el.get('cx', 0)); ey = float(el.get('cy', 0))
            rx = float(el.get('rx', el.get('r', 0))); ry = float(el.get('ry', el.get('r', 0)))
            k = 0.5523
            # 4호 큐빅 원 근사
            segs = []
            P = [(ex + rx, ey), (ex, ey + ry), (ex - rx, ey), (ex, ey - ry)]
            CPs = [((ex + rx, ey + ry * k), (ex + rx * k, ey + ry)), ((ex - rx * k, ey + ry), (ex - rx, ey + ry * k)),
                   ((ex - rx, ey - ry * k), (ex - rx * k, ey - ry)), ((ex + rx * k, ey - ry), (ex + rx, ey - ry * k))]
            for qi in range(4):
                x0, y0 = P[qi]; x1, y1 = P[(qi + 1) % 4]; (c1x, c1y), (c2x, c2y) = CPs[qi]
                segs.append([round((x0 - cx) / R, 4), round((y0 - cy) / R, 4), round((c1x - cx) / R, 4), round((c1y - cy) / R, 4),
                             round((c2x - cx) / R, 4), round((c2y - cy) / R, 4), round((x1 - cx) / R, 4), round((y1 - cy) / R, 4)])
            layers.append({'fill': fill or '#000', 'subs': [segs]})
    return layers


if __name__ == '__main__':
    out = {}
    for name, fn in SOURCES:
        L = extract(os.path.join(SVG_DIR, fn))
        nseg = sum(len(s) for l in L for s in l['subs'])
        print(f'{name:16s} layers={len(L):3d}  cubic segs={nseg:4d}   ({fn})')
        out[name] = L
    dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fruit_vec.json')
    with open(dst, 'w') as f:
        json.dump(out, f)
    print('[OK] fruit_vec.json', os.path.getsize(dst), 'bytes')

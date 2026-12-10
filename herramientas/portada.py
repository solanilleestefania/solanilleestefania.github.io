import re, sys, html

SRC = sys.argv[1] if len(sys.argv) > 1 else 'herramientas/marca/escritorio.svg'

svg = open(SRC, encoding='utf-8').read()
paths = re.findall(r'<path d="([^"]+)"([^>]*)/>', svg)
fills = [(d, re.search(r'fill="([^"]+)"', a).group(1)) for d, a in paths if 'stroke' not in a]
stroke_d = next(d for d, a in paths if 'stroke' in a)


def tokens(d):
    return re.findall(r'[MLHVCZ]|-?\d*\.?\d+(?:e-?\d+)?', d)


def subpaths(d):
    parts = re.split(r'(?=M)', d)
    return [p.strip() for p in parts if p.strip()]


def points(sp):
    pts, cmd, nums, x, y = [], None, [], 0.0, 0.0
    toks = tokens(sp)
    i = 0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            i += 1
            if cmd == 'Z':
                continue
            continue
        if cmd in ('M', 'L'):
            x, y = float(toks[i]), float(toks[i + 1]); i += 2
        elif cmd == 'H':
            x = float(toks[i]); i += 1
        elif cmd == 'V':
            y = float(toks[i]); i += 1
        elif cmd == 'C':
            for k in range(3):
                pts.append((float(toks[i + 2 * k]), float(toks[i + 2 * k + 1])))
            x, y = pts[-1]; i += 6
            continue
        else:
            i += 1
            continue
        pts.append((x, y))
    return pts


def bbox(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


REGIONS = [
    ('pared', (1366, 282, 1452, 384)),
    ('mando', (515, 540, 727, 690)),
    ('telefono', (1198, 678, 1342, 846)),
    ('marco', (1444, 595, 1580, 760)),
    ('pila', (1598, 640, 1806, 872)),
    ('notas', (1403, 858, 1495, 925)),
    ('lapices', (1335, 945, 1482, 1086)),
    ('cuaderno', (855, 818, 1370, 1086)),
    ('taza', (1050, 600, 1136, 706)),
    ('teclado', (675, 495, 1070, 806)),
    ('monitor', (1095, 315, 1446, 712)),
    ('libros', (690, 300, 900, 592)),
    ('pared', (860, -10, 1715, 500)),
]


def region_of(bb):
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    for name, (x0, y0, x1, y1) in REGIONS:
        if x0 <= cx <= x1 and y0 <= cy <= y1 and bb[2] - bb[0] < (x1 - x0) + 40:
            return name
    return 'base'


X_MARKS = ('M1174.5 872.5', 'M1208.05 960.337', 'M1001.5 832.5', 'M1024.36 912.737')
groups = {}
for sp in subpaths(stroke_d):
    bb = bbox(points(sp))
    g = region_of(bb)
    is_x = sp.startswith(X_MARKS)
    groups.setdefault(g, []).append((sp, bb, is_x))

fill_groups = {}
for d, color in fills:
    if d.startswith('M0') or 'H1920' in d:
        continue
    bb = bbox(points(d))
    fill_groups.setdefault(region_of(bb), []).append((d, color))

for g, items in groups.items():
    print(g, len(items))

EXTRA = {'taza': ['M1072 652H1104V674H1072Z', 'M1072 652L1088 664L1104 652'], 'mando': ['M559 603H573M566 596V610', 'M648 606L652 613H644Z', 'M652 614.5a3 3 0 1 0 6 0a3 3 0 1 0 -6 0', 'M645 617.5L651 623.5M651 617.5L645 623.5', 'M638.5 611.5H644.5V617.5H638.5Z']}

LINKS = {
    'monitor': ('index.html#proyectos', 'Proyectos web', (1275, 372), (1000, 300)),
    'telefono': ('molecular.html', 'Trabajos mobile', (1336, 800), (1455, 818)),
    'mando': ('lyro.html', 'Juegos', (600, 598), (560, 505)),
    'taza': ('index.html#contacto', 'Contacto', (1090, 610), (1090, 555)),
    'cuaderno': ('molecular.html#wireframes', 'Cómo trabajo', (1000, 832), (880, 790)),
    'marco': ('index.html#sobre-mi', 'Sobre mí', (1520, 607), (1520, 555)),
}

def affine(tl, tr, bl, w, h):
    a, b = (tr[0] - tl[0]) / w, (tr[1] - tl[1]) / w
    c, d = (bl[0] - tl[0]) / h, (bl[1] - tl[1]) / h
    return f'matrix({a:.5f} {b:.5f} {c:.5f} {d:.5f} {tl[0]} {tl[1]})'

SCREENS = {
    'monitor': [('SKETCH:web', 346, 225,
                 (1110.5, 319), (1440.5, 423.5), (1101, 543.5),
                 '1110.5,319 1440.5,423.5 1400.5,672 1298.5,628.2 1242,604 1101,543.5')],
    'telefono': [('SKETCH:fono', 113, 54,
                  (1227.88, 785.5), (1275.5, 683), (1265, 824.3),
                  '1275.5,683 1313.5,712 1265,824.3 1227.88,785.5')],
    'cuaderno': [('SKETCH:izq', 176, 191,
                  (999.5, 825), (1170.5, 868), (868, 963.57),
                  '999.5,825 1170.5,868 1051.5,1021 868,963.57'),
                 ('SKETCH:der', 176, 191,
                  (1170.5, 868), (1346.5, 914.2), (1051.5, 1021),
                  '1170.5,868 1346.5,914.2 1248.5,1068.5 1051.5,1021')],
    'marco': [('SKETCH:muneco', 90, 112,
               (1476.5, 612.5), (1565, 629.5), (1461, 724),
               '1476.5,612.5 1565,629.5 1547,744 1461,724')],
}

SKETCHES = {
    'muneco': {'fit': 'matrix(0.2535 0 0 0.2535 26.75 7.84)', 'paths': [('M127.09 62.5a60.5 60.5 0 1 0 -121 0a60.5 60.5 0 1 0 121 0', 9), ('M68.59 124V199', 9), ('M1.59 199H141.59', 9), ('M68.59 199V290.5', 9), ('M68.59 290.5L141.59 378.5', 9), ('M68.59 290.5L1.59 378.5', 9)]},
    'fono': {'fit': 'matrix(0.1091 0.2386 -0.2386 0.1091 84.07 -23.33)', 'paths': [('M154.813 168.779C151.637 176.715 150.368 183.679 150.358 193.699C150.353 199.326 152.896 204.683 155.114 209.286C157.126 213.462 161.471 215.825 165.12 218.047C168.275 219.97 171.649 220.289 175.765 219.187C191.625 214.942 198.978 194.591 202.341 185.186C203.703 181.375 203.462 177.068 202.99 172.785C202.014 163.94 196.5 151.299 175.513 151.299L175.384 151.299C172.031 151.298 169.581 151.298 167.817 152.391C164.862 155.386 162.492 158.276 159.847 161.281C158.369 163.342 156.618 166.489 154.813 172.594', 9), ('M201.5 133.781C202.759 128.726 205.945 119.816 220.516 93.0359C224.06 86.4397 225.634 82.9771 226.602 80.7211C227.57 78.4651 227.885 77.5208 228.209 77.5017', 9), ('M150.703 242.236C147.971 246.085 143.557 254.873 139.262 272.529C137.986 277.158 136.657 280.484 135.193 283.637C133.729 286.79 132.171 289.669 131.5 292.828', 9), ('M7.5 289.502C7.5 289.097 7.5 288.692 13.0157 276.536C18.5314 264.379 29.5629 240.484 35.4579 227.365C41.3529 214.245 41.7771 212.625 43.5 208.502', 15), ('M58.5 174.872C59.0203 170.679 61.1172 165.444 64.5305 157.561C66.2771 153.528 67.9439 147.321 70.5689 140.368C74.7706 127.629 80.5567 113.937 82.7994 108.805C83.1975 107.614 83.4577 106.574 83.7257 105.502', 15), ('M99.7413 76.8624C102.179 72.1853 106.281 64.2364 111.786 54.5934C116.502 46.0006 125.121 29.8969 129.84 20.8546C134.56 11.8123 135.119 10.3193 136.5 7.50175', 15)]},
    'web': ['M10 10H336V30H10Z', 'M17 20a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M27 20a3 3 0 1 0 6 0a3 3 0 1 0 -6 0M37 20a3 3 0 1 0 6 0a3 3 0 1 0 -6 0', 'M20 44H66', 'M236 44H262M272 44H298M308 44H326', 'M20 56H326V136H20Z', 'M172 88a14 14 0 1 0 28 0a14 14 0 1 0 -28 0', 'M164 136C166 112 206 112 208 136', 'M32 104H112M32 114H96M32 124H80', 'M20 148H118V210H20Z', 'M124 148H222V210H124Z', 'M228 148H326V210H228Z', 'M28 196H96M132 196H200M236 196H304'],
    'mol': ['M30 7H44M50 7H64M70 7H84', 'M51 28a6 6 0 1 0 12 0a6 6 0 1 0 -12 0', 'M45.2 19.9L41.4 17.3', 'M68.8 18.7L72.6 15.7', 'M47.7 36.7L44.7 39.5', 'M67.5 36.1L70.9 38.7', 'M34 15a4 4 0 1 0 8 0a4 4 0 1 0 -8 0', 'M72 13a4 4 0 1 0 8 0a4 4 0 1 0 -8 0', 'M38 42a4 4 0 1 0 8 0a4 4 0 1 0 -8 0', 'M70 41a4 4 0 1 0 8 0a4 4 0 1 0 -8 0'],
    'yo': ['M29 40C30 20 60 20 61 40', 'M29 46a16 16 0 1 0 32 0a16 16 0 1 0 -32 0', 'M29 44C26 70 22 84 17 98M61 44C64 70 68 84 73 98', 'M38 44H42M48 44H52', 'M40 54C43 57 47 57 50 54', 'M12 112C16 92 30 84 45 84C60 84 74 92 78 112'],
    'izq': ['M22 18H86V150H22Z', 'M22 34H86', 'M30 42H78V74H30Z', 'M30 42L78 74M78 42L30 74',
            'M30 84H74M30 92H66M30 100H70', 'M34 124H74V136H34Z', 'M94 84H118M112 78L118 84L112 90',
            'M126 40H162V130H126Z', 'M126 52H162', 'M132 62H156V86H132Z', 'M132 96H154M132 104H148'],
    'der': ['M18 20H72V48H18Z', 'M24 30H62M24 38H52', 'M72 34C92 34 100 50 104 66M97 62L104 66L106 59',
            'M84 70H150V98H84Z', 'M90 80H140M90 88H124', 'M117 98V122M111 116L117 122L123 116',
            'M86 124H148V154H86Z', 'M92 134H136M92 142H120', 'M18 112C26 106 32 118 40 112C48 106 54 118 62 112',
            'M18 128C26 122 32 134 40 128C48 122 54 134 62 128'],
}

ORDER = ['base', 'pared', 'libros', 'monitor', 'teclado', 'mando', 'taza', 'telefono', 'marco', 'pila', 'cuaderno', 'notas', 'lapices']

out, defs, n = [], [], 0
for gname in ORDER:
    items = groups.get(gname, [])
    link = LINKS.get(gname)
    body = []
    for d, color in fill_groups.get(gname, []):
        cls = 'tint' if color.upper() == '#D9D9D9' else 'paper'
        body.append(f'<path class="{cls}" d="{d}"/>')
    for k, (img, w, h, tl, tr, bl, poly) in enumerate(SCREENS.get(gname, [])):
        cid = f'clip-{gname}-{k}'
        defs.append(f'<clipPath id="{cid}"><polygon points="{poly}"/></clipPath>')
        if img.startswith('SKETCH:'):
            sk = SKETCHES[img[7:]]
            if isinstance(sk, dict):
                inner = ''.join(f'<path style="--k:{i};stroke-width:{wd}" pathLength="1" d="{d}"/>' for i, (d, wd) in enumerate(sk['paths']))
                paths = f'<g transform="{sk["fit"]}">{inner}</g>'
            else:
                paths = ''.join(f'<path style="--k:{i}" pathLength="1" d="{d}"/>' for i, d in enumerate(sk))
            body.append(f'<g class="sk" clip-path="url(#{cid})"><g transform="{affine(tl, tr, bl, w, h)}">{paths}</g></g>')
            continue
        W = ((tr[0] - tl[0]) ** 2 + (tr[1] - tl[1]) ** 2) ** .5
        H = ((bl[0] - tl[0]) ** 2 + (bl[1] - tl[1]) ** 2) ** .5
        body.append(f'<g class="screen" clip-path="url(#{cid})"><image href="{img}" width="{W:.1f}" height="{H:.1f}" preserveAspectRatio="xMidYMid slice" transform="{affine(tl, tr, bl, W, H)}"/></g>')
    for sp, bb, is_x in items:
        cls = 'ln x' if is_x else 'ln'
        body.append(f'<path class="{cls}" style="--n:{n}" pathLength="1" d="{sp}"/>')
        n += 1
    if link:
        href, label, (cx, ay), (lx, ly) = link
        xs = [b[0] for _, b, _ in items] + [b[2] for _, b, _ in items]
        ys = [b[1] for _, b, _ in items] + [b[3] for _, b, _ in items]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        tw = len(label) * 13 + 28
        if gname in EXTRA:
            body.append('<g class="sk">' + ''.join(f'<path style="--k:{i}" pathLength="1" d="{d}"/>' for i, d in enumerate(EXTRA[gname])) + '</g>')
        body.append(f'<rect class="hit" x="{x0 - 8}" y="{y0 - 8}" width="{x1 - x0 + 16}" height="{y1 - y0 + 16}"/>')
        body.append(
            f'<circle class="ring" cx="{cx:.0f}" cy="{ay:.0f}" r="9"/><circle class="dot" cx="{cx:.0f}" cy="{ay:.0f}" r="9"/>'
            f'<g class="tag"><path class="lead-line" d="M{cx:.0f} {ay:.0f} L{lx} {ly}"/>'
            f'<rect class="tag-bg" x="{lx - tw / 2:.0f}" y="{ly - 19}" width="{tw}" height="38" rx="19"/>'
            f'<text x="{lx}" y="{ly + 6}" text-anchor="middle">{html.escape(label)}</text></g>')
        out.append(f'<a class="obj" style="--g:{len([o for o in out if o.startswith("<a")])}" href="{href}" aria-label="{html.escape(label)}">{"".join(body)}</a>')
    else:
        out.append(f'<g class="part">{"".join(body)}</g>')

TOTAL = n
done = f'{TOTAL * 9 + 600}ms'
drawing = (f'<svg class="desk" viewBox="0 0 1920 1080" style="--done:{done}" role="group" aria-label="Dibujo lineal de mi escritorio">'
           f'<defs>{"".join(defs)}</defs>{"".join(out)}</svg>')

HERO = f'''<section id="inicio" class="hero">
    <div class="stage">
      {drawing}
      <div class="name-card">
        <div class="name-main">
          <p class="hello">Hola, soy</p>
          <h1>Estefania Solanille</h1>
          <p class="role">Diseño UX/UI · Web &amp; Mobile</p>
        </div>
        <div class="cells" aria-hidden="true">
          <span><b>LUGAR</b>Buenos Aires</span>
          <span><b>AÑO</b>2026</span>
          <span><b>ESCALA</b>1:1</span>
        </div>
      </div>
      <p class="hint">Pasá el mouse por los objetos</p>
    </div>
  </section>'''

page = open('index.html', encoding='utf-8').read()
i = page.index('<section id="inicio"')
j = page.index('</section>', i) + len('</section>')
page = page[:i] + HERO + page[j:]
open('index.html', 'w', encoding='utf-8', newline='\n').write(page)
print('líneas:', TOTAL, '-> index.html')

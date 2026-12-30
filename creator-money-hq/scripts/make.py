#!/usr/bin/env python3
"""Build a private money tracker page from one brand file.

  make.py looks   brand.json -o looks.html [--mix 0|1|2]   one preview page, three looks, made-up numbers
  make.py build   brand.json --look bold|soft|studio -o index.html [--mix N]   the real, empty page
  make.py extract index.html -o brand.json                 get the brand file back out of a built page

Only the Python standard library is needed. Pillow, when present, shrinks big logos.
"""
import argparse, base64, html, io, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, '..', 'assets', 'template.html')

CURRENCIES = {  # code: symbol, name, decimals
 'NGN': ('₦','Naira',0), 'USD': ('$','US dollars',2), 'GBP': ('£','Pounds',2), 'EUR': ('€','Euros',2), 'GHS': ('GH₵','Cedis',2),
 'KES': ('KSh','Kenyan shillings',0), 'ZAR': ('R','Rand',2), 'UGX': ('USh','Ugandan shillings',0), 'TZS': ('TSh','Tanzanian shillings',0),
 'RWF': ('FRw','Rwandan francs',0), 'XOF': ('CFA','CFA francs',0), 'XAF': ('FCFA','Central African francs',0), 'EGP': ('E£','Egyptian pounds',2),
 'MAD': ('DH','Dirhams',2), 'INR': ('₹','Rupees',0), 'PKR': ('Rs','Pakistani rupees',0), 'PHP': ('₱','Philippine pesos',0), 'IDR': ('Rp','Rupiah',0),
 'CAD': ('C$','Canadian dollars',2), 'AUD': ('A$','Australian dollars',2), 'NZD': ('NZ$','New Zealand dollars',2), 'JPY': ('¥','Yen',0),
 'BRL': ('R$','Reais',2), 'MXN': ('MX$','Mexican pesos',2), 'AED': ('AED ','UAE dirhams',2), 'SAR': ('SAR ','Saudi riyals',2),
 'SGD': ('S$','Singapore dollars',2), 'CHF': ('CHF ','Swiss francs',2), 'SEK': ('SEK ','Swedish kronor',0), 'NOK': ('NOK ','Norwegian kroner',0),
 'DKK': ('DKK ','Danish kroner',0), 'JMD': ('J$','Jamaican dollars',0), 'TTD': ('TT$','Trinidad dollars',2)}

# ---------------------------------------------------------------- colour
def rgb(h):
    raw = h; h = h.strip().lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    if not re.fullmatch(r'[0-9a-fA-F]{6}', h): sys.exit(f'"{raw}" is not a hex colour. Use a form like #1a2b3c.')
    return [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
lin = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
gam = lambda c: 12.92*c if c <= .0031308 else 1.055*c**(1/2.4)-.055
def lch(h):
    r, g, b = map(lin, rgb(h))
    l, m, s = (.4122214708*r+.5363325363*g+.0514459929*b)**(1/3), (.2119034982*r+.6806995451*g+.1073969566*b)**(1/3), (.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    L, a, B = .2104542553*l+.793617785*m-.0040720468*s, 1.9779984951*l-2.428592205*m+.4505937099*s, .0259040371*l+.7827717662*m-.808675766*s
    return L, math.hypot(a, B), math.degrees(math.atan2(B, a)) % 360
def mk(L, C, h):
    """OKLCH to hex. Chroma drops until the colour fits the screen."""
    L = min(1, max(0, L)); C = max(0, C)
    while True:
        a, B = C*math.cos(math.radians(h)), C*math.sin(math.radians(h))
        l, m, s = (L+.3963377774*a+.2158037573*B)**3, (L-.1055613458*a-.0638541728*B)**3, (L-.0894841775*a-1.291485548*B)**3
        c = [4.0767416621*l-3.3077115913*m+.2309699292*s, -1.2684380046*l+2.6097574011*m-.3413193965*s, -.0041960863*l-.7034186147*m+1.707614701*s]
        if C < .002 or all(-.0005 <= v <= 1.0005 for v in c):
            return '#'+''.join('%02x' % round(255*min(1, max(0, gam(max(0, v))))) for v in c)
        C *= .96
def lum(h): r, g, b = map(lin, rgb(h)); return .2126*r+.7152*g+.0722*b
def con(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x+.05)/(y+.05)
def tint(c, L, maxC): l, C, h = lch(c); return mk(L, min(C, maxC), h)
def dist(a, b):
    (l1, c1, h1), (l2, c2, h2) = lch(a), lch(b); p = math.radians
    return math.sqrt((l1-l2)**2+(c1*math.cos(p(h1))-c2*math.cos(p(h2)))**2+(c1*math.sin(p(h1))-c2*math.sin(p(h2)))**2)
def darken_to(c, bg, r):
    L, C, h = lch(c)
    while con(mk(L, C, h), bg) < r and L > 0: L -= .01
    return mk(L, C, h)
def on(bg, ink):
    """Readable text colour for a background."""
    best = max((ink, '#ffffff'), key=lambda x: con(x, bg))
    return best if con(best, bg) >= 4.5 else max(('#000000', '#ffffff'), key=lambda x: con(x, bg))
def solid(c, ink, card):
    """The brand colour as a button: kept as it is when it can be, deepened only if words on it or its edge would be hard to see."""
    if con(c, card) < 1.35: return ink, on(ink, ink)
    if con(ink, c) >= 4.5 and lch(c)[0] > .62: return c, ink
    c = darken_to(c, '#ffffff', 4.5); return c, '#ffffff'
def series(cols, card):
    out = []
    for c in cols:
        L, C, h = lch(c)
        while con(mk(L, C, h), card) < 1.7: L -= .02
        for step in range(40):
            v = mk(L, C, h)
            if all(dist(v, o) > .15 for o in out): break
            if step % 2: h = (h+42) % 360; C = max(C, .09)
            else: L = L-.13 if L > .55 else L+.2
        out.append(v)
    return out

# ---------------------------------------------------------------- the three looks
PAIRS = {'bold': ('Archivo', 'Archivo'), 'soft': ('Outfit', 'DM Sans'), 'studio': ('DM Serif Display', 'DM Sans')}
NOTES = {'bold': 'Strong outlines', 'soft': 'Round and calm', 'studio': 'Side menu, big numbers'}
def palette(cfg, mix):
    c = cfg.get('colors') or {}
    P = c.get('primary') or sys.exit('brand.json needs colors.primary')
    L, C, h = lch(P)
    if C < .025: h2 = 250; S0, A0 = mk(.55, .03, h2), mk(.62, .14, 30)   # a black, white or grey brand
    else: S0, A0 = mk(.55, max(.08, C*.8), (h+45) % 360), mk(.72, max(.1, C*.8), (h+165) % 360)
    S, A = c.get('secondary') or S0, c.get('accent') or A0
    if c.get('secondary') and not c.get('accent'): S, A = S0, c['secondary']   # two brand colours: the second one does the highlights
    roles = [P, S, A]; roles = roles[mix % 3:]+roles[:mix % 3]
    dark = c.get('dark') or min((P, S, A), key=lambda x: lch(x)[0])
    dl, dc, dh = lch(dark); ink = dark if con(dark, '#ffffff') >= 13 else mk(.22, min(dc, .035), dh)
    return roles+[ink, c.get('light')]
def look(kind, cfg, mix):
    P, S, A, ink, light = palette(cfg, mix); given = (cfg.get('colors') or {}).values(); w = '#ffffff'; v = {'ink': ink, 'paper': w}
    good, bad = '#1c6b3a', '#b3261e'
    if kind == 'bold':
        bg = light or tint(P, .982, .014); card = tint(P, .995, .004); nav = P; nf = on(nav, ink); hov = tint(P, .945, .05)
        L, C, h = lch(P); nh = mk(L+.06 if lum(nf) < .3 else L-.06, C, h)
        asoft = tint(A, .9, .065); kp = tint(P, .88, .1)
        v.update(bg=bg, card=card, nav=nav, **{'nav-fg': nf, 'nav-hover': nh, 'on': bg, 'on-fg': ink, 'on-line': ink, 'hover': hov, 'accent': A, 'accent-soft': asoft,
          'keep': f'radial-gradient(120% 150% at 0% 0%,{asoft},transparent 62%),{kp}', 'keep-fg': ink, 'btn': ink, 'btn-fg': tint(P, .93, .07), 'btn-line': ink, 'line': ink, 'field': ink,
          'sh': f'5px 5px 0 {ink}', 'cs': 'none', 'r': '10px', 'ri': '8px', 'bw': '1.5px'})
        cols = [ink, A, S, P]; inv = dict(paper=tint(P, .935, .04), panel=tint(P, .875, .06)); checks = [(ink, kp), (ink, asoft), (nf, nh)]
    elif kind == 'soft':
        bg = tint(P, .965, .022); card = w; btn, bf = solid(P, ink, w); hov = tint(P, .95, .035); asoft = tint(A, .93, .05)
        v.update(bg=bg, card=card, nav=w, **{'nav-fg': ink, 'nav-hover': hov, 'on': btn, 'on-fg': bf, 'on-line': 'transparent', 'hover': hov, 'accent': A, 'accent-soft': asoft,
          'keep': btn, 'keep-fg': bf, 'btn': btn, 'btn-fg': bf, 'btn-line': btn, 'line': tint(P, .915, .018), 'field': tint(P, .72, .03),
          'sh': f'0 24px 60px -18px {ink}55', 'cs': f'0 1px 2px {ink}0d,0 10px 26px -14px {ink}33', 'r': '20px', 'ri': '12px', 'bw': '1px'})
        cols = [btn, A, S, tint(P, .82, .1)]; inv = dict(paper=w, panel=tint(P, .955, .03)); checks = [(bf, btn), (ink, hov)]
    else:
        # a pale brand colour turns muddy when it is made dark, so a darker brand colour leads the menu if there is one
        D = P if lch(P)[0] <= .62 else min([x for x in (S, A) if x in given and lch(x)[0] < .55] or [ink if lch(P)[0] > .8 else P], key=lambda x: lch(x)[0])
        L, C, h = lch(D); nav = D if con(D, w) >= 9 else (mk(.3, min(max(C, .03), .13), h) if C >= .025 else ink)
        while con(nav, w) < 9: nav = mk(lch(nav)[0]-.02, lch(nav)[1], h)
        n = lch(nav); bg = tint(P, .985, .006); card = w; hov = tint(P, .955, .025); asoft = tint(A, .935, .045); act = mk(max(n[0]+.11, .3), n[1], n[2])
        nf = tint(P, .97, .015)
        v.update(bg=bg, card=card, nav=nav, **{'nav-fg': nf, 'nav-hover': act, 'on': act, 'on-fg': w, 'on-line': 'transparent', 'hover': hov, 'accent': A, 'accent-soft': asoft,
          'keep': nav, 'keep-fg': nf, 'btn': nav, 'btn-fg': nf, 'btn-line': nav, 'line': tint(P, .885, .012), 'field': tint(P, .7, .02),
          'sh': f'0 20px 50px -16px {ink}55', 'cs': 'none', 'r': '4px', 'ri': '4px', 'bw': '1px'})
        cols = [nav, A, S, tint(P, .8, .09)]; inv = dict(paper=w, panel=tint(P, .965, .012)); checks = [(nf, nav), (w, act), (nf, act)]
    v['muted'] = darken_to(tint(ink, .5, .025), v['hover'], 4.6); v['soft'] = tint(P, .925, .025)
    v['on-accent'] = on(v['accent'], ink)
    v['good'], v['bad'] = darken_to(good, v['bg'], 4.6), darken_to(bad, v['bg'], 4.6)
    v['c1'], v['c2'], v['c3'], v['c4'] = series(cols, v['card'])
    v.update(shade=ink+'44', faint=darken_to('#8a8a8a', w, 4.5), faint2='#c4c4c4', lift=ink+'1f', lift2=ink+'47')
    v.update({'ring-a': '#80828a', 'ring-b': '#f5f5f7', 'ring-c': '#c6c7cc', 'hole': v['soft'], 'tick': '#1c9a52'})
    own = ((cfg.get('looks') or {}).get(kind) or {}); v.update(own.get('vars') or {})
    f = cfg.get('fonts') or {}; dh, db = PAIRS[kind]
    head, body = f.get('heading') or f.get('body') or dh, f.get('body') or (db if not f.get('heading') else 'DM Sans')
    hw = int(f.get('heading_weight') or (400 if head == 'DM Serif Display' else 800))
    stack = lambda n: f'"{n}",system-ui,sans-serif'
    v.update(f=stack(body), h=stack(head), hw=str(hw))
    inv.update(ink=ink, hw=hw, tint=tint(P, .9, .055)); inv['head'] = P if con(P, inv['paper']) >= 4.5 else (ink if lch(P)[0] > .78 else darken_to(P, inv['paper'], 4.6))
    inv['line'] = darken_to(tint(ink, .5, .03), inv['panel'], 4.6)
    checks += [(ink, v['bg']), (ink, v['card']), (ink, v['hover']), (v['muted'], v['bg']), (v['muted'], v['card']), (v['muted'], v['hover']), (v['btn-fg'], v['btn']), (v['on-fg'], v['on']),
               (v['nav-fg'], v['nav']), (ink, v['accent-soft']), (v['on-accent'], v['accent']), (inv['head'], inv['paper']), (inv['ink'], inv['panel']), ('#111111', inv['tint'])]
    bad_pairs = [(a, b, round(con(a, b), 2)) for a, b in checks if a.startswith('#') and b.startswith('#') and con(a, b) < 4.5]
    return dict(id=kind, vars=v, inv=inv, fonts={head, body}, theme=dict(name=own.get('name') or kind.capitalize(), note=own.get('note') or NOTES[kind], look=kind, inv=inv, heading=stack(head), body=stack(body)), bad=bad_pairs)

# ---------------------------------------------------------------- files
def datafile(path, base):
    p = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.exists(p): sys.exit(f'Cannot find {p}')
    return p
def logo(cfg, base):
    p = cfg.get('logo')
    if not p: return ''
    if p.startswith('data:image/'): return p
    p = datafile(p, base); ext = p.lower().rsplit('.', 1)[-1]; raw = open(p, 'rb').read()
    if ext == 'svg': return 'data:image/svg+xml;base64,'+base64.b64encode(raw).decode()
    try:
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGBA'); im.thumbnail((700, 700)); o = io.BytesIO(); im.save(o, 'PNG')
        return 'data:image/png;base64,'+base64.b64encode(o.getvalue()).decode()          # saving again also drops hidden details in the file
    except ImportError:
        if ext not in ('png', 'jpg', 'jpeg', 'webp'): sys.exit('Save the logo as a PNG, JPG, WebP or SVG first.')
        return f'data:image/{"jpeg" if ext == "jpg" else ext};base64,'+base64.b64encode(raw).decode()
def fontfaces(cfg, base):
    out = []
    for f in (cfg.get('fonts') or {}).get('files') or []:
        if f['src'].startswith('data:'): uri = f['src']
        else:
            p = datafile(f['src'], base); ext = p.lower().rsplit('.', 1)[-1]
            uri = f'data:font/{ext};base64,'+base64.b64encode(open(p, 'rb').read()).decode()
        fam = re.sub(r'["\\<>{};]', '', f['family']); wt = re.sub(r'[^0-9 ]', '', str(f.get('weight', '400 800')))
        out.append((fam, f'@font-face{{font-family:"{fam}";src:url({uri});font-weight:{wt};font-display:swap}}', {**f, 'src': uri}))
    return out
def fontlinks(names, own):
    out = []
    for n in sorted(names-own):
        q = re.sub(r'[^A-Za-z0-9 ]', '', n).replace(' ', '+')
        # the plain link always works; the second adds bold weights and is simply skipped by the browser if the font has none
        out += [f'<link href="https://fonts.googleapis.com/css2?family={q}{w}&display=swap" rel="stylesheet">' for w in ('', ':wght@400;500;600;700;800')]
    return '\n'.join(out)
def app(cfg, base, looks, preview, logo_uri):
    b = cfg.get('base_currency') or 'USD'; codes = [b]+[c for c in cfg.get('currencies') or [] if c != b]; cur = {}
    for c in codes:
        o = (cfg.get('custom_currencies') or {}).get(c)
        if not o and c not in CURRENCIES: sys.exit(f'I do not know {c}. Add it to custom_currencies with symbol, name and decimals.')
        s, n, d = (o['symbol'], o['name'], o.get('decimals', 2)) if o else CURRENCIES[c]
        cur[c] = {'s': s, 'n': n, 'd': d}
    if 'USD' in cur and not any(x in cur for x in ('CAD', 'AUD', 'NZD', 'SGD', 'JMD', 'TTD')): cur['USD']['n'] = 'Dollars'
    rates = {c: float((cfg.get('rates') or {}).get(c) or 0) for c in codes if c != b}
    miss = [c for c, r in rates.items() if r <= 0]
    if miss: sys.exit(f'brand.json needs rates for {", ".join(miss)}: how many {b} one unit is worth.')
    show = cfg.get('show') if cfg.get('show') in cur else b
    a = dict(name=cfg.get('name', ''), business=cfg.get('business', ''), base=b, currencies=cur, rates=rates, show=show, shops=cfg.get('shops') or [], taxPct=cfg.get('tax_percent') or 0,
             logo=logo_uri, themes={l['id']: l['theme'] for l in looks})
    if preview: a.update(preview=True, demoUsd=1 if b == 'USD' else rates.get('USD') or float(cfg.get('usd_in_base') or 1))
    return a
def js(o): return json.dumps(o, ensure_ascii=False).replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
def page(cfg, base, kinds, mix, preview):
    t = open(TEMPLATE, encoding='utf-8').read(); looks = [look(k, cfg, mix) for k in kinds]; faces = fontfaces(cfg, base); uri = logo(cfg, base); warn = False
    for l in looks:
        for a, b, r in l['bad']: warn = True; print(f'  look {l["id"]}: {a} on {b} is {r}, hard to read. Change it in looks.{l["id"]}.vars.')
    title = cfg.get('title') or 'Money HQ'
    css = '\n'.join(f'{":root" if i == 0 else ""}{"," if i == 0 else ""}:root[data-theme-id={l["id"]}]{{color-scheme:light;'+';'.join(f'--{k}:{v}' for k, v in l['vars'].items())+'}' for i, l in enumerate(looks))
    a = app(cfg, base, looks, preview, uri)
    if not preview:   # so that "extract" can hand the brand file back later
        keep = {k: v for k, v in cfg.items() if k != 'logo'}; keep['logo'] = uri
        if faces: keep['fonts'] = {**keep['fonts'], 'files': [f[2] for f in faces]}
        keep.update(chosen_look=kinds[0], mix=mix); a['brand'] = {k: v for k, v in keep.items() if k not in ('logo',)}
        if faces: a['brand']['fonts'] = {**keep['fonts'], 'files': '@css'}
    names = set().union(*[l['fonts'] for l in looks])
    for k, x in {'__FONTLINKS__': fontlinks(names, {f[0] for f in faces}), '__FONTFACES__': '\n'.join(f[1] for f in faces), '__THEMECSS__': css, '__THEME_ID__': kinds[0], '__LOOK__': kinds[0],
                 '__THEMECOLOR__': looks[0]['vars']['nav'], '__NAME__': html.escape(title), '__TITLE__': html.escape(title+(': three looks' if preview else ''))}.items(): t = t.replace(k, x)
    return t.replace('/*APP-START*/{}/*APP-END*/', '/*APP-START*/'+js(a)+'/*APP-END*/'), looks, warn
def extract(path):
    t = open(path, encoding='utf-8').read(); m = re.search(r'/\*APP-START\*/(.*?)/\*APP-END\*/', t, re.S)
    if not m: sys.exit('This page was not made with this skill.')
    a = json.loads(m.group(1)); c = a.get('brand') or sys.exit('This is a preview page. Extract from the real page.')
    if a.get('logo'): c['logo'] = a['logo']
    if (c.get('fonts') or {}).get('files') == '@css':
        c['fonts']['files'] = [dict(family=x[0], src=x[1], weight=x[2]) for x in re.findall(r'@font-face\{font-family:"([^"]+)";src:url\((data:[^)]+)\);font-weight:([^;]+);', t)]
    return c
def main():
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest='cmd', required=True)
    for n in ('looks', 'build', 'extract'):
        q = s.add_parser(n); q.add_argument('src'); q.add_argument('-o', '--out', required=True)
        if n != 'extract': q.add_argument('--mix', type=int, default=None)
        if n == 'build': q.add_argument('--look', required=True, choices=list(PAIRS))
    a = p.parse_args()
    if a.cmd == 'extract':
        json.dump(extract(a.src), open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); print('Saved', a.out); return
    cfg = json.load(open(a.src, encoding='utf-8')); base = os.path.dirname(os.path.abspath(a.src)); mix = a.mix if a.mix is not None else cfg.get('mix', 0)
    t, looks, warn = page(cfg, base, list(PAIRS) if a.cmd == 'looks' else [a.look], mix, a.cmd == 'looks')
    open(a.out, 'w', encoding='utf-8').write(t)
    for l in looks: v = l['vars']; print(f'{l["theme"]["name"]}: menu {v["nav"]}, page {v["bg"]}, button {v["btn"]}, accent {v["accent"]}, fonts {v["h"].split(",")[0]} and {v["f"].split(",")[0]}')
    print(('Some words are hard to read, see above. ' if warn else 'Every colour pair is readable. ')+f'Saved {a.out} ({len(t)//1024} KB)')
if __name__ == '__main__': main()

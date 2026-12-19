import os, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1920, 1080
FPS = 30
CW, CH = 2880, 1620          # still canvas (1.5x) for zoompan
IMG = '/home/claude/imgs/wikipedia/'
CHAR = (28, 26, 23); CREAM = (233, 223, 201); TAN = (201, 180, 138); RUST = (181, 72, 47)
FS_B = '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
FS_R = '/usr/share/fonts/truetype/freefont/FreeSerif.ttf'
FS_I = '/usr/share/fonts/truetype/freefont/FreeSerifItalic.ttf'
SANS = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
SANS_R = '/usr/share/fonts/opentype/inter/Inter-Regular.otf'

def font(p, s): return ImageFont.truetype(p, s)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def ease_io(t): t = max(0, min(1, t)); return 3 * t * t - 2 * t ** 3

def vignette(size, strength=0.55):
    w, h = size
    y, x = np.ogrid[:h, :w]
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2)
    m = 1 - strength * np.clip(d - 0.55, 0, 1) ** 1.4
    return m[..., None].astype(np.float32)

_VIG = {}
def apply_vig(img, s=0.55):
    k = (img.size, s)
    if k not in _VIG: _VIG[k] = vignette(img.size, s)
    a = np.asarray(img, dtype=np.float32) * _VIG[k]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def grade(im):
    im = ImageEnhance.Color(im).enhance(0.88)
    im = ImageEnhance.Contrast(im).enhance(1.05)
    warm = Image.new('RGB', im.size, (255, 232, 196))
    return Image.blend(im, warm, 0.07)

def bug(img, scale=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    f = font(SANS, int(22 * scale))
    t = 'VANISHED MAIN STREET'
    w = d.textlength(t, font=f)
    d.text((img.width - w - 50 * scale, img.height - 62 * scale), t, font=f, fill=(233, 223, 201, 120))

def make_still(src, out):
    im = Image.open(IMG + src)
    if im.mode not in ('RGB',): im = im.convert('RGB')
    im.draft('RGB', (CW, CH)) if hasattr(im, 'draft') else None
    nw, nh = im.size
    # background: cover + blur + darken
    sc = max(CW / nw, CH / nh)
    bg = im.resize((max(1, int(nw * sc / 4)), max(1, int(nh * sc / 4))), Image.BILINEAR)
    bg = bg.filter(ImageFilter.GaussianBlur(14)).resize((int(nw * sc), int(nh * sc)), Image.BILINEAR)
    l, t = (bg.width - CW) // 2, (bg.height - CH) // 2
    bg = bg.crop((l, t, l + CW, t + CH))
    bg = ImageEnhance.Brightness(bg).enhance(0.38)
    bg = Image.blend(bg, Image.new('RGB', bg.size, (40, 30, 20)), 0.25)
    # foreground fit
    maxw, maxh = int(CW * 0.80), int(CH * 0.80)
    s = min(maxw / nw, maxh / nh, 1.75)
    fw, fh = int(nw * s), int(nh * s)
    fg = grade(im.resize((fw, fh), Image.LANCZOS))
    x, y = (CW - fw) // 2, (CH - fh) // 2 - 10
    # shadow
    sh = Image.new('L', (CW, CH), 0)
    ImageDraw.Draw(sh).rectangle((x + 10, y + 22, x + fw + 10, y + fh + 22), fill=200)
    sh = sh.filter(ImageFilter.GaussianBlur(36))
    bg.paste(Image.new('RGB', (CW, CH), (0, 0, 0)), (0, 0), sh)
    # border
    d = ImageDraw.Draw(bg)
    d.rectangle((x - 9, y - 9, x + fw + 8, y + fh + 8), fill=(233, 223, 201))
    bg.paste(fg, (x, y))
    bg = apply_vig(bg, 0.5)
    bug(bg, 1.5)
    bg.save(out, quality=92)

# ---------- card backgrounds ----------
_BG = None
def paper_bg():
    global _BG
    if _BG is None:
        rng = np.random.default_rng(3)
        y, x = np.ogrid[:H, :W]
        d = np.sqrt(((x - W * 0.5) / (W * 0.6)) ** 2 + ((y - H * 0.5) / (H * 0.6)) ** 2)
        base = np.array(CHAR, dtype=np.float32)
        a = base[None, None, :] * (1.12 - 0.35 * np.clip(d, 0, 1.2)[..., None])
        a += rng.normal(0, 3.0, (H, W, 1))
        _BG = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    return _BG.copy()

def text_c(d, xy, s, f, fill, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def spaced(d, cx, y, s, f, fill, sp=8):
    ws = [d.textlength(c, font=f) for c in s]
    tot = sum(ws) + sp * (len(s) - 1)
    x = cx - tot / 2
    for c, w in zip(s, ws):
        d.text((x, y), c, font=f, fill=fill, anchor='lm'); x += w + sp

PA = json.load(open('/home/claude/vid/pa.json'))['coordinates'][0]
TOWNS = {'Pithole': (41.52, -79.56), 'Austin': (41.63, -78.09), 'Concrete City': (41.20, -75.98),
         'Scotia': (40.77, -77.93), 'Rausch Gap': (40.46, -76.50), 'Alvira': (41.07, -76.88)}

def proj(lon, lat, box):
    lons = [p[0] for p in PA]; lats = [p[1] for p in PA]
    k = math.cos(math.radians(41))
    minx, maxx, miny, maxy = min(lons) * k, max(lons) * k, min(lats), max(lats)
    x0, y0, x1, y1 = box
    sc = min((x1 - x0) / (maxx - minx), (y1 - y0) / (maxy - miny))
    ox = x0 + ((x1 - x0) - (maxx - minx) * sc) / 2
    oy = y0 + ((y1 - y0) - (maxy - miny) * sc) / 2
    return (ox + (lon * k - minx) * sc, oy + (maxy - lat) * sc)

def seg_points(pts, frac):
    # polyline progressively
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(L); target = tot * frac; out = [pts[0]]; acc = 0
    for i, l in enumerate(L):
        if acc + l <= target: out.append(pts[i + 1]); acc += l
        else:
            r = (target - acc) / l if l else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r)); break
    return out

def draw_alpha_text(img, xy, s, f, fill, alpha, anchor='lm'):
    lay = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text(xy, s, font=f, fill=tuple(fill) + (int(255 * alpha),), anchor=anchor)
    img.paste(lay, (0, 0), lay)

def fade_io(t, dur, fi=0.5, fo=0.5):
    return min(1, t / fi, max(0, (dur - t) / fo)) if dur > 0 else 1

def card_town(name, county, idx, total, done, dur):
    box = (1080, 150, 1800, 930)
    path = [proj(p[0], p[1], box) for p in PA]
    fN, fC, fS = font(FS_B, 150), font(FS_I, 54), font(SANS, 26)
    for i in range(int(dur * FPS)):
        t = i / FPS
        img = paper_bg(); d = ImageDraw.Draw(img, 'RGBA')
        # outline draws on
        pr = ease(t / 1.4)
        pts = seg_points(path + [path[0]], pr)
        if len(pts) > 2 and pr >= 0.999:
            d.polygon(path, fill=(233, 223, 201, 22))
        d.line(pts, fill=CREAM + (255,), width=4, joint='curve')
        # previous pins
        for n in done:
            px, py = proj(TOWNS[n][1], TOWNS[n][0], box)
            d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=TAN + (140,))
        # current pin
        px, py = proj(TOWNS[name][1], TOWNS[name][0], box)
        tp = (t - 1.0) / 0.5
        if tp > 0:
            drop = ease(tp); yy = py - (1 - drop) * 90
            for k in range(3):
                rt = ((t - 1.4 - k * 0.45) % 1.35) / 1.35 if t > 1.4 else 0
                if t > 1.4:
                    r = 14 + rt * 60
                    d.ellipse((px - r, py - r, px + r, py + r), outline=RUST + (int(200 * (1 - rt)),), width=3)
            d.ellipse((px - 13, yy - 13, px + 13, yy + 13), fill=RUST + (255,), outline=CREAM + (255,), width=3)
        # text
        a = ease((t - 0.3) / 0.7); off = (1 - a) * 40
        draw_alpha_text(img, (150, 330 - off), f'NO. {idx} OF {total}', fS, TAN, a)
        draw_alpha_text(img, (150, 470 - off), name.upper(), fN, CREAM, a)
        a2 = ease((t - 0.7) / 0.7)
        draw_alpha_text(img, (150, 590 - (1 - a2) * 30), county, fC, TAN, a2)
        ln = ease((t - 0.6) / 0.8)
        d.line((150, 650, 150 + 420 * ln, 650), fill=RUST + (255,), width=4)
        f = fade_io(t, dur, 0.0001, 0.5)
        if f < 1: img = Image.blend(Image.new('RGB', img.size, CHAR), img, f)
        yield img

def card_chart(title, pts, xlabels, ymax, dur, unit='', note=None, logy=False, fmt=lambda v: f'{v:,.0f}', hold=1.0):
    # pts: list of values; line draws progressively with big number
    fT, fL, fB = font(FS_B, 64), font(SANS_R, 26), font(FS_B, 170)
    x0, x1, y0, y1 = 260, 1660, 840, 330
    n = len(pts)
    def X(i): return x0 + (x1 - x0) * i / (n - 1)
    def Y(v): return y0 - (y0 - y1) * (math.log10(max(v, 1)) / math.log10(ymax) if logy else v / ymax)
    P = [(X(i), Y(v)) for i, v in enumerate(pts)]
    draw_t = max(0.5, dur - hold - 0.5)
    for i in range(int(dur * FPS)):
        t = i / FPS
        img = paper_bg(); d = ImageDraw.Draw(img, 'RGBA')
        draw_alpha_text(img, (260, 170), title.upper(), font(SANS, 30), TAN, ease(t / 0.6))
        d.line((260, y0, x1, y0), fill=TAN + (120,), width=2)
        for k in range(1, 4):
            yy = y0 - (y0 - y1) * k / 4
            d.line((x0, yy, x1, yy), fill=TAN + (40,), width=1)
        prog = ease_io((t - 0.4) / draw_t)
        segf = prog * (n - 1)
        cur = pts[0]
        vis = [P[0]]
        for k in range(n - 1):
            if segf >= k + 1: vis.append(P[k + 1])
            elif segf > k:
                r = segf - k; vis.append((P[k][0] + (P[k + 1][0] - P[k][0]) * r, P[k][1] + (P[k + 1][1] - P[k][1]) * r)); break
        if len(vis) > 1: d.line(vis, fill=RUST + (255,), width=7, joint='curve')
        # number
        k = min(n - 1, int(segf)); r = segf - k if k < n - 1 else 0
        cur = pts[k] + ((pts[k + 1] - pts[k]) * r if k < n - 1 else 0)
        draw_alpha_text(img, (260, 560 - 0), '', fB, CREAM, 1)
        for j in range(n):
            if segf >= j - 0.001:
                a = ease((segf - j + 0.2) / 0.5) if j > 0 else ease(t / 0.6)
                d.ellipse((P[j][0] - 11, P[j][1] - 11, P[j][0] + 11, P[j][1] + 11), fill=CREAM + (int(255 * a),), outline=RUST + (255,), width=3)
                lab = xlabels[j]
                d.text((P[j][0], y0 + 46), lab, font=fL, fill=TAN + (int(255 * a),), anchor='mm')
                d.text((P[j][0], P[j][1] - 40), fmt(pts[j]) + unit, font=font(FS_B, 40), fill=CREAM + (int(255 * a),), anchor='mm')
        if note: draw_alpha_text(img, (260, 960), note, font(FS_I, 30), TAN, ease((t - 1) / 1) * 0.8)
        f = fade_io(t, dur, 0.4, 0.5)
        if f < 1: img = Image.blend(Image.new('RGB', img.size, CHAR), img, f)
        yield img

def card_text(lines, dur, sub=None, big=True, color=CREAM, bgimg=None, stagger=0.35):
    # lines: list of (text, size, color) fade-in staggered
    for i in range(int(dur * FPS)):
        t = i / FPS
        img = paper_bg()
        if bgimg is not None:
            z = 1 + 0.04 * t / dur
            b = bgimg.resize((int(W * z), int(H * z)), Image.BILINEAR)
            l, tp = (b.width - W) // 2, (b.height - H) // 2
            img = Image.blend(img, b.crop((l, tp, l + W, tp + H)), 0.35)
            img = apply_vig(img, 0.6)
        n = len(lines); gap = 130
        y = H / 2 - (n - 1) * gap / 2
        for k, (s, sz, col) in enumerate(lines):
            a = ease((t - 0.3 - k * stagger) / 0.7)
            f = font(FS_B, sz) if sz > 60 else font(FS_I if col == TAN else FS_R, sz)
            draw_alpha_text(img, (W / 2, y + k * gap + (1 - a) * 24), s, f, col, a, 'mm')
        f = fade_io(t, dur, 0.4, 0.5)
        if f < 1: img = Image.blend(Image.new('RGB', img.size, CHAR), img, f)
        yield img

def card_title(dur, bgimg):
    logo = Image.open('/home/claude/logo-preview.png').convert('RGBA').resize((150, 150), Image.LANCZOS)
    for i in range(int(dur * FPS)):
        t = i / FPS
        z = 1.0 + 0.06 * t / dur
        b = bgimg.resize((int(W * z), int(H * z)), Image.BILINEAR)
        l, tp = (b.width - W) // 2, (b.height - H) // 2
        img = ImageEnhance.Brightness(b.crop((l, tp, l + W, tp + H))).enhance(0.35)
        img = apply_vig(img, 0.7)
        a0 = ease((t - 0.2) / 0.8)
        lay = logo.copy(); lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a0)))
        img.paste(lay, (W // 2 - 75, 250), lay)
        draw_alpha_text(img, (W / 2, 520), 'GHOST TOWNS', font(FS_B, 170), CREAM, ease((t - 0.6) / 0.9), 'mm')
        draw_alpha_text(img, (W / 2, 690), 'OF PENNSYLVANIA', font(FS_B, 120), CREAM, ease((t - 1.1) / 0.9), 'mm')
        a3 = ease((t - 1.8) / 0.8)
        d = ImageDraw.Draw(img, 'RGBA')
        d.line((W / 2 - 220 * a3, 785, W / 2 + 220 * a3, 785), fill=RUST + (255,), width=4)
        draw_alpha_text(img, (W / 2, 850), 'The America that disappeared.', font(FS_I, 50), TAN, ease((t - 2.3) / 0.8), 'mm')
        f = fade_io(t, dur, 0.6, 0.8)
        if f < 1: img = Image.blend(Image.new('RGB', img.size, (0, 0, 0)), img, f)
        yield img

def card_bars(dur):
    # Austin: designed 30 ft vs built ~20 ft
    fT = font(SANS, 30)
    for i in range(int(dur * FPS)):
        t = i / FPS
        img = paper_bg(); d = ImageDraw.Draw(img, 'RGBA')
        draw_alpha_text(img, (260, 170), 'THE AUSTIN DAM: DESIGN VS. REPORTED BUILD', fT, TAN, ease(t / 0.6))
        base = 900; sc = 17
        for col, (lab, ft, cx, c, dashed) in enumerate([('DESIGNED', 30, 640, TAN, False), ('REPORTED BUILT', 20, 1240, RUST, False)]):
            g = ease((t - 0.6 - col * 0.9) / 1.2)
            h = ft * sc * 1.0 * g
            w = 260
            d.rectangle((cx - w / 2, base - h, cx + w / 2, base), fill=c + (230,))
            d.line((cx - 260, base, cx + 260, base), fill=CREAM + (150,), width=2)
            if g > 0.98:
                a = ease((t - 0.6 - col * 0.9 - 1.2) / 0.5)
                draw_alpha_text(img, (cx, base - h - 60), f'{ft} ft thick', font(FS_B, 64), CREAM, a, 'mm')
            draw_alpha_text(img, (cx, base + 50), lab, font(SANS, 28), TAN, ease((t - 0.4) / 0.6), 'mm')
        # missing slab
        a = ease((t - 4.0) / 0.8)
        if a > 0:
            lay = Image.new('RGBA', img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
            for k in range(0, 260, 16):
                ld.line((1740, 900 + 6 + k * 0.7, 1740 + 150, 900 + 6 + k * 0.7), fill=CREAM + (int(220 * a),), width=3)
            img.paste(lay, (0, 0), lay)
            draw_alpha_text(img, (1815, 830), 'seepage cutoff slab:', font(FS_I, 36), TAN, a, 'mm')
            draw_alpha_text(img, (1815, 875), 'never built', font(FS_B, 46), CREAM, a, 'mm')
        f = fade_io(t, dur, 0.4, 0.5)
        if f < 1: img = Image.blend(Image.new('RGB', img.size, CHAR), img, f)
        yield img

def render_frames(gen, out):
    tmp = out + '.tmp.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for fr in gen:
        if fr.size != (W, H): fr = fr.resize((W, H))
        p.stdin.write(fr.convert('RGB').tobytes())
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, out)
    else: raise SystemExit('encode failed ' + out)

"""Drawing toolkit + expressive face rig for RasoiSense v2."""
import math, random
import numpy as np, skia

W, H, FPS = 1920, 1080, 30
TTF = '/home/user/ttf/'
FONT = {w: skia.Typeface.MakeFromFile(f'{TTF}fredoka-{w}.ttf') for w in (400, 500, 600, 700)}
BALOO = skia.Typeface.MakeFromFile(f'{TTF}baloo-800.ttf')
INK = '#3A2418'

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ease_io(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_in(x): x = clamp(x); return x ** 3
def ease_back(x, s=1.7): x = clamp(x) - 1; return x * x * ((s + 1) * x + s) + 1
def ease_el(x):
    x = clamp(x)
    if x in (0, 1): return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * (2 * math.pi) / 3) + 1
def tw(t, t0, t1, a, b, e=ease_io): return a + (b - a) * e((t - t0) / max(1e-6, t1 - t0))
def win(t, t0, t1, f=0.25): return clamp((t - t0) / f) * clamp((t1 - t) / f)

_cc = {}
def C(h, a=255):
    k = (h, a)
    if k not in _cc:
        s = h.lstrip('#'); _cc[k] = skia.Color(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(clamp(a, 0, 255)))
    return _cc[k]
def mix(h1, h2, t):
    a = [int(h1[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(h2[i:i + 2], 16) for i in (1, 3, 5)]
    return '#' + ''.join(f'{int(lerp(x, y, clamp(t))):02x}' for x, y in zip(a, b))
def shade(h, k=0.78): return mix(h, '#2a1020', 1 - k)
def light(h, k=0.25): return mix(h, '#fff6e0', k)

def P(col, stroke=None, a=255, cap=skia.Paint.kRound_Cap, blur=0):
    p = skia.Paint(AntiAlias=True, Color=C(col, a) if isinstance(col, str) else col)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p

def rrect(x, y, w, h, r): p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)); return p
def oval(cx, cy, rx, ry): p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p
def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p
def blob(pts):
    """smooth closed curve through points (Catmull-Rom -> cubic)"""
    n = len(pts); p = skia.Path(); p.moveTo(*pts[0])
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        p.cubicTo(*c1, *c2, *p2)
    p.close(); return p

def filled(c, path, fill, lw=4.5, a=255, sh=None, off=(10, 12), hl=None):
    """cel-shaded fill: base, inner shadow crescent, highlight, outline"""
    c.drawPath(path, P(fill, a=a))
    if sh is not False:
        c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True)
        inv = skia.Path(path); inv.offset(-off[0], -off[1])
        sp = skia.Path(); sp.addRect(path.getBounds().makeOutset(60, 60)); sp = skia.Op(sp, inv, skia.PathOp.kDifference_PathOp) or sp
        c.drawPath(sp, P(sh or shade(fill), a=int(a * 0.85)))
        if hl:
            hp = skia.Path(path); hp.offset(off[0] * 0.5, off[1] * 0.5)
            hp2 = skia.Op(path, hp, skia.PathOp.kDifference_PathOp)
            if hp2: c.drawPath(hp2, P(light(fill, 0.35), a=int(a * 0.6)))
        c.restore()
    if lw: c.drawPath(path, P(INK, lw, a=a))

def text(c, s, x, y, size, col=INK, w=600, align='c', a=255, font=None, stroke=None, shadow=False):
    f = skia.Font(font or FONT[w], size); f.setEdging(skia.Font.Edging.kSubpixelAntiAlias)
    tw_ = f.measureText(s)
    if align == 'c': x -= tw_ / 2
    elif align == 'r': x -= tw_
    if shadow: c.drawString(s, x + size * 0.05, y + size * 0.07, f, P('#000000', a=a * 0.35, blur=size * 0.04))
    if stroke: c.drawString(s, x, y, f, P(stroke[0], stroke[1], a=a))
    c.drawString(s, x, y, f, P(col, a=a))
    return tw_

# ------------------------------------------------------------ emotions
EMO = {
    'neutral':   dict(bl=0, br=0, ba=0, eo=1, es=0, ps=1, mc=.25, mw=1, blush=0, sweat=0, vein=0, teeth=0, spark=0, tear=0),
    'happy':     dict(bl=.4, br=.4, ba=-.15, eo=1, es=1, ps=1, mc=1, mw=1.25, blush=.7),
    'grin':      dict(bl=.5, br=.5, ba=-.1, eo=1.05, es=0, ps=1.05, mc=1, mw=1.35, blush=.5, teeth=1),
    'panic':     dict(bl=.75, br=.75, ba=-.9, eo=1.35, ps=.5, mc=-.7, mw=1.3, sweat=1),
    'worried':   dict(bl=.35, br=.35, ba=-.75, eo=1.05, ps=.9, mc=-.55, mw=.85, sweat=.6),
    'angry':     dict(bl=-.55, br=-.55, ba=1, eo=.72, ps=.85, mc=-.8, mw=1.1, vein=1),
    'furious':   dict(bl=-.7, br=-.7, ba=1.2, eo=.8, ps=.6, mc=-.9, mw=1.4, vein=1, teeth=1),
    'shocked':   dict(bl=1, br=1, ba=-.2, eo=1.5, ps=.4, mc=-.25, mw=.75),
    'confused':  dict(bl=.85, br=-.35, ba=0, eo=1.05, ps=.9, mc=-.25, mw=.75),
    'sheepish':  dict(bl=.35, br=.35, ba=-.65, eo=.9, ps=1, mc=.65, mw=1.35, teeth=1, sweat=.8, blush=.5),
    'smug':      dict(bl=.6, br=-.15, ba=.2, eo=.58, ps=1, mc=.75, mw=1.05),
    'suspicious': dict(bl=-.35, br=.35, ba=.5, eo=.42, ps=1, mc=-.35, mw=.7),
    'relieved':  dict(bl=.25, br=.25, ba=-.35, eo=.12, ps=1, mc=.85, mw=1.1, blush=.35),
    'absorbed':  dict(bl=.45, br=.45, ba=-.2, eo=1.25, ps=1.35, mc=-.1, mw=.55, spark=1),
    'proud':     dict(bl=.25, br=.25, ba=-.1, eo=.5, es=1, ps=1, mc=.9, mw=1.1, blush=.4),
    'stern':     dict(bl=-.2, br=-.2, ba=.6, eo=.85, ps=.9, mc=-.45, mw=.9),
    'bored':     dict(bl=-.1, br=-.1, ba=.1, eo=.5, ps=.9, mc=-.2, mw=.8),
    'mortified': dict(bl=.6, br=.6, ba=-1, eo=1.2, ps=.45, mc=-.5, mw=1.2, blush=1, sweat=1, teeth=1),
    'determined': dict(bl=-.3, br=-.3, ba=.7, eo=.9, ps=1, mc=.3, mw=1.0),
}
DEF = EMO['neutral']
def emo_vec(name): d = dict(DEF); d.update(EMO[name]); return d
def emo_at(keys, t, blend=0.18):
    """keys: list of (time, name) sorted"""
    cur = keys[0][1]; prev = cur; t0 = -9
    for kt, nm in keys:
        if t >= kt: prev, cur, t0 = cur, nm, kt
    a, b = emo_vec(prev), emo_vec(cur); k = ease_io((t - t0) / blend)
    return {key: lerp(a[key], b[key], k) for key in a}

def face(c, t, e, mouth=0.0, wide=0.5, look=(0, 0), blink=False, skin='#C68A62', scale=1.0, nose=True,
         brow_col='#24160F', eye_dx=38, eye_y=-8, mouth_y=48, lash=False, glasses=False, seed=0):
    """draws in head-local coords (head radius ~100). e = emotion vector"""
    c.save(); c.scale(scale, scale)
    lw = 4.2
    # blush
    if e['blush'] > 0.02:
        for s in (-1, 1):
            c.drawOval(skia.Rect.MakeLTRB(s * 62 - 24, 18, s * 62 + 24, 38), P('#FF6F7D', a=120 * e['blush'], blur=6))
    # eyes
    eo = e['eo'] * (0.06 if blink else 1)
    for s in (-1, 1):
        ex, ey = s * eye_dx, eye_y
        if e['es'] > 0.5 and not blink:  # happy arc
            pth = skia.Path(); pth.moveTo(ex - 18, ey + 6); pth.quadTo(ex, ey - 20, ex + 18, ey + 6)
            c.drawPath(pth, P(INK, 6.5))
        else:
            rx, ry = 19 + 2 * max(0, eo - 1), 23 * max(eo, 0.06)
            r = skia.Rect.MakeLTRB(ex - rx, ey - ry, ex + rx, ey + ry)
            if ry > 3:
                c.drawOval(r, P('#FFFFFF'))
                c.save(); c.clipRect(r) if False else None
                op = skia.Path(); op.addOval(r); c.clipPath(op, skia.ClipOp.kIntersect, True)
                pr = 12 * e['ps']
                px, py = ex + look[0] * 8, ey + look[1] * 7 + 2
                c.drawCircle(px, py, pr + 2, P('#4A2A1A'))
                c.drawCircle(px, py, pr * 0.62, P('#120A08'))
                c.drawCircle(px - pr * 0.35, py - pr * 0.4, max(2.5, pr * 0.32), P('#FFFFFF'))
                if e['spark'] > 0.3:
                    c.drawCircle(px + pr * 0.35, py + pr * 0.3, pr * 0.2, P('#FFFFFF'))
                    c.drawCircle(px - pr * 0.1, py + pr * 0.45, pr * 0.12, P('#BFE8FF'))
                # upper lid shading
                c.drawOval(skia.Rect.MakeLTRB(ex - rx - 4, ey - ry - 10, ex + rx + 4, ey - ry + 8), P(shade(skin, .85), a=110))
                c.restore()
                c.drawOval(r, P(INK, lw))
                # lid line thicker on top
                pth = skia.Path(); pth.addArc(r, 200, 140); c.drawPath(pth, P(INK, lw + 2.5))
                if lash:
                    c.drawLine(ex + s * rx * 0.85, ey - ry * 0.55, ex + s * (rx + 9), ey - ry * 0.8, P(INK, 3.5))
            else:
                c.drawLine(ex - 18, ey + 2, ex + 18, ey + 2, P(INK, 6))
                pth = skia.Path(); pth.moveTo(ex - 18, ey + 2); pth.quadTo(ex, ey + 10, ex + 18, ey + 2); c.drawPath(pth, P(INK, 4))
        if glasses:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(ex - 30, ey - 26, ex + 30, ey + 24), 16, 16), P('#5A4636', 4))
            c.drawLine(ex - s * 30, ey - 6, ex - s * 34 if False else ex - s * 30, ey - 6, P('#5A4636', 4))
    if glasses: c.drawLine(-eye_dx + 30, eye_y - 6, eye_dx - 30, eye_y - 6, P('#5A4636', 4))
    # brows
    for s, raise_ in ((-1, e['bl']), (1, e['br'])):
        ex = s * eye_dx; by = eye_y - 40 - 16 * raise_ - (6 if e['eo'] > 1.2 else 0)
        inner_dy = e['ba'] * 11; outer_dy = -e['ba'] * 5
        pth = skia.Path()
        x_in, x_out = ex - s * 20, ex + s * 22
        pth.moveTo(x_in, by + inner_dy); pth.quadTo(ex, by - 6 + (inner_dy + outer_dy) / 2 - 3, x_out, by + outer_dy + 4)
        c.drawPath(pth, P(brow_col, 10))
    # nose
    if nose:
        pth = skia.Path(); pth.moveTo(-4, 6); pth.quadTo(-14, 26, -2, 30); pth.quadTo(6, 31, 10, 27)
        c.drawPath(pth, P(shade(skin, .6), 4))
    # mouth
    mw = 30 * e['mw'] * (0.85 + 0.3 * wide)
    cy_ = mouth_y; curve = e['mc']
    o = clamp(mouth)
    cl = (-mw, cy_ - curve * 12); cr = (mw, cy_ - curve * 12)
    if o < 0.07 and e['teeth'] < 0.5:
        pth = skia.Path(); pth.moveTo(*cl); pth.quadTo(0, cy_ + curve * 14, *cr); c.drawPath(pth, P(INK, 5.5))
        if curve > 0.5:  # dimples
            for s in (-1, 1): c.drawLine(s * (mw + 2), cy_ - curve * 12 - 4, s * (mw + 6), cy_ - curve * 12 + 3, P(INK, 3.5))
    else:
        oh = 6 + 42 * o + (12 if e['teeth'] > 0.5 else 0)
        rw = mw * (1.05 - 0.35 * (1 - wide) * o)
        top = cy_ - curve * 6 - 4 - 6 * o
        bot = cy_ + oh - curve * 4
        pth = skia.Path(); pth.moveTo(-rw, cy_ - curve * 12)
        pth.cubicTo(-rw * 0.5, top, rw * 0.5, top, rw, cy_ - curve * 12)
        pth.cubicTo(rw * 0.6, bot + 4, -rw * 0.6, bot + 4, -rw, cy_ - curve * 12); pth.close()
        c.drawPath(pth, P('#5B1720'))
        c.save(); c.clipPath(pth, skia.ClipOp.kIntersect, True)
        c.drawOval(skia.Rect.MakeLTRB(-rw * 0.6, bot - 14, rw * 0.6, bot + 14), P('#E0606E'))  # tongue
        c.drawRect(skia.Rect.MakeLTRB(-rw, top - 10, rw, top + 9 + (8 if e['teeth'] > 0.5 else 0)), P('#FFFFFF'))
        if e['teeth'] > 0.5 and o < 0.25:
            c.drawRect(skia.Rect.MakeLTRB(-rw, bot - 12, rw, bot + 10), P('#FFFFFF'))
            for k in range(-3, 4): c.drawLine(k * rw / 4, top, k * rw / 4, bot, P('#D8D2CC', 2))
            c.drawLine(-rw, (top + bot) / 2 + 3, rw, (top + bot) / 2 + 3, P('#B9A9A0', 2.5))
        c.restore()
        c.drawPath(pth, P(INK, 5))
    # extras
    if e['sweat'] > 0.05:
        ph = (t * 0.9 + seed) % 1
        sx, sy = 86, -60 + 50 * ph
        sp = skia.Path(); sp.moveTo(sx, sy - 26); sp.quadTo(sx + 17, sy, sx, sy + 9); sp.quadTo(sx - 17, sy, sx, sy - 26); sp.close()
        a = 255 * e['sweat'] * (1 - ph * 0.6)
        c.drawPath(sp, P('#9ED8FF', a=a)); c.drawPath(sp, P(INK, 3.5, a=a)); c.drawCircle(sx - 4, sy - 2, 3, P('#FFFFFF', a=a))
    if e['vein'] > 0.05:
        a = 255 * e['vein']; vx, vy = 58, -78; k = 1 + 0.12 * math.sin(t * 14)
        c.save(); c.translate(vx, vy); c.scale(k, k)
        for ang in (45, 135, 225, 315):
            c.save(); c.rotate(ang); pth = skia.Path(); pth.moveTo(4, -9); pth.quadTo(12, 0, 4, 9); c.drawPath(pth, P('#E0283C', 5.5, a=a)); c.restore()
        c.restore()
    c.restore()

class LipSync:
    """per-frame mouth open + width from audio (envelope + spectral centroid)"""
    def __init__(self): self.tracks = []
    def add(self, start, audio, sr):
        hop = sr // FPS; n = len(audio) // hop
        op, wd = np.zeros(n), np.zeros(n)
        for k in range(n):
            seg = audio[k * hop:(k + 1) * hop]
            r = np.sqrt(np.mean(seg ** 2)) + 1e-9
            op[k] = r
            sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
            fr = np.fft.rfftfreq(len(seg), 1 / sr)
            wd[k] = (sp * fr).sum() / (sp.sum() + 1e-9)
        op = op / (np.percentile(op, 95) + 1e-9)
        op = np.clip((op - 0.08) * 1.25, 0, 1)
        # smooth + quantize a little for snappy cartoon look
        op = np.convolve(op, [0.25, 0.5, 0.25], 'same')
        wd = np.clip((wd - 900) / 2200, 0, 1)
        self.tracks.append((start, op, wd))
    def at(self, t):
        o, w = 0.0, 0.5
        for st, op, wd in self.tracks:
            k = int((t - st) * FPS)
            if 0 <= k < len(op) and op[k] > o: o, w = float(op[k]), float(wd[k])
        return o, w

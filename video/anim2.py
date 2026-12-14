import sys, subprocess, json, math, random
import numpy as np, soundfile as sf
from chars import *

VO = 'vo'
CAP = {l.split('\t')[0]: l.rstrip('\n').split('\t')[1] for l in open('script.tsv', encoding='utf8')}
DUR = {}
for k in CAP:
    try:
        a, sr = sf.read(f'{VO}/{k}.wav'); DUR[k] = len(a) / sr
    except Exception:
        DUR[k] = 1.5

# ------------------------------------------------------------- schedule
T = {}; SFX = []
def say(k, at): T[k] = at; return at + DUR[k]
def sfx(n, at, g=0.8): SFX.append((n, at, g * (0.55 if n in ('whoosh', 'steam') else 1.0)))
t = 0.6
e = say('n01', t)
T['mom_in'] = e + 0.2; e = say('m01', e + 0.55); sfx('pop', T['mom_in'])
e = say('r01', e + 0.25)
T['w1'] = e + 0.35; sfx('whistle', T['w1'], 0.45)
e = say('r01b', T['w1'] + 1.05); sfx('ding', T['r01b'] + 0.05, 0.5)
T['lap'] = e + 0.35; sfx('whoosh', T['lap']); sfx('ding', T['lap'] + 0.3, 0.6)
e = say('b01', T['lap'] + 0.7)
e = say('r02', e + 0.25)
T['w2'] = e + 0.35; sfx('whistle', T['w2'], 0.45); T['w2f'] = T['w2'] + 1.0; sfx('whistle_far', T['w2f'], 0.6)
e = say('r03', T['w2f'] + 0.9)
T['infl'] = e + 0.2; sfx('drumroll', T['infl'], 0.5)
e = say('n02', e + 0.35)
T['noir'] = e + 0.35; sfx('jazz', T['noir'] - 0.1, 0.9)
e = say('n03', T['noir'] + 0.3)
e = say('r04', e + 0.3)
T['scr'] = e + 0.3; sfx('scratch', T['scr'])
T['phone'] = T['scr'] + 0.45; sfx('whoosh', T['phone']); sfx('ding', T['phone'] + 0.6, 0.6)
e = say('n04', T['phone'] + 0.3)
T['w3'] = e + 0.3; sfx('whistle', T['w3'], 0.45)
e = say('s01', T['w3'] + 1.0); T['knob'] = T['s01'] + DUR['s01'] - 0.4; sfx('pop', T['knob'], 0.6)
e = say('r05', e + 0.35)
T['ump'] = e + 0.2; sfx('whoosh', T['ump'])
e = say('s02', T['ump'] + 0.4); T['stamp'] = T['s02'] + min(2.3, DUR['s02'] * 0.38); sfx('drumroll', T['s02'] + 0.2, 0.45); sfx('stamp', T['stamp'])
e = say('r06', e + 0.25); sfx('toot', T['r06'] + 0.1, 0.5)
T['mont'] = e + 0.5; sfx('whoosh', T['mont'])
e = say('h01', T['mont'] + 0.3)
for k in ('h02', 'h03', 'h04'): e = say(k, e + 0.35); sfx('pop', T[k] + 0.05, 0.5)
e = say('h05', e + 0.35); sfx('pop', T['h05'] + 0.05, 0.5)
sfx('buzz', T['h05'] + DUR['h05'] * 0.5, 0.6); e += 0.8
e = say('h06', e + 0.35); sfx('pop', T['h06'] + 0.05, 0.5); sfx('ding', T['h06'] + 0.3, 0.5)
T['cmp'] = e + 0.5; sfx('whoosh', T['cmp'])
e = say('r09', T['cmp'] + 0.45)
T['tbl'] = e + 0.35; sfx('whoosh', T['tbl'])
e = say('w02', T['tbl'] + 0.6)
e = say('w03', e + 0.4)
WF2 = (0.50, 0.66, 0.84); WF3 = (0.20, 0.44, 0.64, 0.82)
for fr in WF2: sfx('pop', T['w02'] + DUR['w02'] * fr, 0.45)
for fr in WF3: sfx('pop', T['w03'] + DUR['w03'] * fr, 0.45)
sfx('stamp', T['w03'] + DUR['w03'] + 0.1, 0.8); e = T['w03'] + DUR['w03'] + 1.4
T['nani'] = e + 0.5; sfx('whoosh', T['nani'])
e = say('n06', T['nani'] + 0.4)
T['alert'] = e + 0.3; sfx('siren', T['alert'], 0.6)
e = say('s03', T['alert'] + 0.3)
T['ping'] = e + 0.25; sfx('buzz', T['ping'], 0.7)
e = say('r07', T['ping'] + 0.35)
e = say('g01', e + 0.3)
T['out'] = e + 0.4; sfx('whoosh', T['out']); sfx('ding', T['out'] + 0.5, 0.6)
e = say('n07', T['out'] + 0.5)
T['momend'] = e + 0.15; sfx('pop', T['momend'])
e = say('m02', T['momend'] + 0.3)
e = say('r08', e + 0.2); sfx('scratch', T['r08'] - 0.05, 0.5)
TOTAL = e + 2.6
END = TOTAL

LIPS = {}
def build_lips():
    for who in 'nmrbsghw':
        LIPS[who] = LipSync()
    for k, st in T.items():
        if k in DUR and k in CAP:
            try: a, sr = sf.read(f'{VO}/{k}.wav')
            except Exception: continue
            if a.ndim > 1: a = a.mean(1)
            LIPS[k[0]].add(st, a, sr)
def lip(who, t): return LIPS[who].at(t)

def speaking(k, t): return k in T and T[k] <= t < T[k] + DUR[k]
def blinkf(t, seed): return (math.sin(t * 1.7 + seed * 13) + math.sin(t * 0.9 + seed * 5)) > 1.93

# emotion tracks
EM_R = [(0, 'happy'), (T['mom_in'] + 0.3, 'sheepish'), (T['w1'], 'shocked'), (T['r01b'], 'grin'), (T['lap'] + 0.3, 'panic'),
        (T['r02'], 'sheepish'), (T['w2'] + 0.2, 'shocked'), (T['r03'], 'confused'), (T['infl'], 'panic'), (T['noir'], 'suspicious'),
        (T['r04'] + 0.2, 'suspicious'), (T['r04'] + DUR['r04'] * 0.55, 'worried'), (T['scr'], 'shocked'), (T['phone'] + 0.6, 'happy'),
        (T['r05'], 'worried'), (T['stamp'], 'relieved'), (T['r06'], 'grin'), (T['r09'], 'confused'), (T['ping'], 'shocked'), (T['r07'], 'panic'),
        (T['out'], 'happy'), (T['r08'] - 0.1, 'mortified')]
EM_M = [(0, 'angry'), (T['m01'] + DUR['m01'] * 0.5, 'furious'), (T['momend'], 'proud'), (T['m02'] + DUR['m02'] * 0.45, 'smug')]
EM_B = [(0, 'bored'), (T['b01'] + 1.2, 'stern'), (T['r02'] + 0.8, 'suspicious')]
EM_C = [(0, 'happy'), (T['w1'], 'grin'), (T['w1'] + 1.4, 'stern'), (T['w2'], 'angry'), (T['infl'], 'furious'), (T['noir'], 'furious'),
        (T['w3'] + 0.2, 'grin'), (T['knob'], 'relieved'), (T['r06'], 'happy')]
EM_N = [(0, 'absorbed'), (T['alert'] + 1.0, 'absorbed'), (T['g01'] - 0.3, 'sheepish')]

# ------------------------------------------------------------- backgrounds (cached)
def draw_kitchen(c, night=False):
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 800)], [C('#FBE9C9'), C('#F2D3A2')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    # upper cabinets
    for x in range(-20, 900, 230):
        filled(c, rrect(x, -30, 220, 250, 14), '#B9784F', off=(10, 10)); c.drawLine(x + 110, 60, x + 110, 140, P('#7A4A2E', 6)) if False else None
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 22, 10, 176, 180), 10, 10), P('#9C5F3C', 4))
        c.drawCircle(x + 190, 170, 7, P('#E9C46A')); c.drawCircle(x + 190, 170, 7, P(INK, 3))
    # backsplash tiles
    for y in range(400, 780, 64):
        for x in range(0 if (y // 64) % 2 else -32, W, 64):
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 2, y + 2, 60, 60), 8, 8), P('#F7E9CF'))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + 2, y + 2, 60, 60), 8, 8), P('#E3C79A', 2.5))
    # window with city
    wx, wy, ww, wh = 1160, 90, 520, 330
    filled(c, rrect(wx - 18, wy - 18, ww + 36, wh + 36, 20), '#F5F0E6', off=(8, 8))
    sky = skia.GradientShader.MakeLinear([skia.Point(0, wy), skia.Point(0, wy + wh)],
                                         [C('#2B3A67' if night else '#8FD0F0'), C('#E7A07A' if night else '#DDF3FA')])
    c.save(); c.clipRect(skia.Rect.MakeXYWH(wx, wy, ww, wh))
    c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), skia.Paint(Shader=sky))
    c.drawCircle(wx + 420, wy + 70, 42, P('#FFF1B0', blur=4))
    for i, (bx, bw, bh, col) in enumerate([(0, 120, 200, '#E7B98F'), (110, 90, 260, '#D59A7A'), (190, 140, 170, '#F0C9A0'),
                                           (320, 110, 240, '#C98A6E'), (420, 130, 190, '#E5B08C')]):
        filled(c, rrect(wx + bx, wy + wh - bh, bw, bh + 20, 4), col, lw=3, off=(8, 0))
        for yy in range(wy + wh - bh + 18, wy + wh, 34):
            for xx in range(wx + bx + 14, wx + bx + bw - 20, 30):
                c.drawRect(skia.Rect.MakeXYWH(xx, yy, 14, 18), P('#FFF3C4' if (xx + yy + i) % 3 == 0 else '#7C6A8A', a=220))
    # the neighbour's window (Sharma uncle)
    filled(c, rrect(wx + 340, wy + 150, 70, 54, 4), '#FFE6A8', lw=3)
    c.restore()
    c.drawLine(wx + ww / 2, wy, wx + ww / 2, wy + wh, P('#F5F0E6', 14)); c.drawLine(wx, wy + wh / 2, wx + ww, wy + wh / 2, P('#F5F0E6', 14))
    c.drawRect(skia.Rect.MakeXYWH(wx, wy, ww, wh), P(INK, 5))
    # plant on sill
    filled(c, rrect(wx + 30, wy + wh + 2, 80, 60, 10), '#C8553D', off=(6, 6))
    for k in range(6):
        a = -90 + (k - 2.5) * 22
        lp = oval(wx + 70 + math.cos(math.radians(a)) * 40, wy + wh - 10 + math.sin(math.radians(a)) * 40, 14, 26)
        c.save(); c.rotate(0); filled(c, lp, '#4E9A4A', lw=3, off=(4, 4)); c.restore()
    # spice shelf
    filled(c, rrect(980, 300, 140, 16, 4), '#9C5F3C', lw=3.5)
    for i, col in enumerate(['#E2533C', '#F2B134', '#7DB36B']):
        filled(c, rrect(988 + i * 44, 254, 38, 46, 8), col, lw=3.5, off=(4, 4)); filled(c, rrect(986 + i * 44, 246, 42, 14, 5), '#6B4430', lw=3)
    # hanging utensils
    c.drawLine(40, 300, 420, 300, P('#9AA3AD', 8))
    for i, x in enumerate([90, 170, 260, 350]):
        c.drawLine(x, 300, x, 360 + i * 8, P('#9AA3AD', 6))
        filled(c, oval(x, 390 + i * 8, 26 + i * 3, 30 + i * 2), '#C9CFD6', lw=3.5, off=(5, 5))
    # counter
    top = skia.GradientShader.MakeLinear([skia.Point(0, 770), skia.Point(0, 820)], [C('#5E6B73'), C('#3E4850')])
    c.drawRect(skia.Rect.MakeXYWH(0, 772, W, 48), skia.Paint(Shader=top)); c.drawLine(0, 772, W, 772, P(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(0, 820, W, 260), P('#B07A52'))
    for x in range(0, W, 320):
        filled(c, rrect(x + 16, 846, 288, 214, 12), '#C08A60', lw=4, off=(8, 8))
        c.drawLine(x + 140, 952, x + 180, 952, P(INK, 9)); c.drawLine(x + 140, 952, x + 180, 952, P('#E9C46A', 4))
    c.drawRect(skia.Rect.MakeXYWH(0, 820, W, 14), P('#000000', a=60))

BG = {}
def get_bg(name):
    if name not in BG:
        s = skia.Surface(W, H); c = s.getCanvas()
        if name == 'kitchen': draw_kitchen(c)
        elif name == 'noir': draw_kitchen(c, night=True)
        elif name == 'living': draw_living(c)
        elif name == 'office': draw_office(c)
        BG[name] = s.makeImageSnapshot()
    return BG[name]

def counter_front(c):
    """front part of counter that covers characters' lower bodies"""
    top = skia.GradientShader.MakeLinear([skia.Point(0, 770), skia.Point(0, 820)], [C('#5E6B73'), C('#3E4850')])
    c.drawRect(skia.Rect.MakeXYWH(0, 772, W, 48), skia.Paint(Shader=top)); c.drawLine(0, 772, W, 772, P(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(0, 820, W, 400), P('#B07A52'))
    for x in range(0, W, 320):
        filled(c, rrect(x + 16, 846, 288, 214, 12), '#C08A60', lw=4, off=(8, 8))
        c.drawLine(x + 140, 952, x + 180, 952, P(INK, 9)); c.drawLine(x + 140, 952, x + 180, 952, P('#E9C46A', 4))
    c.drawRect(skia.Rect.MakeXYWH(0, 820, W, 14), P('#000000', a=60))

def draw_living(c):
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C('#F3D7E3'), C('#E6B9CC')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    for x in range(0, 1200, 120): c.drawLine(x, 0, x, 760, P('#E9C3D3', 30))
    # floor
    c.drawRect(skia.Rect.MakeXYWH(0, 760, W, 320), P('#C79A6B')); c.drawLine(0, 760, W, 760, P(INK, 5))
    for x in range(-200, W, 160): c.drawLine(x, 760, x + 200, H, P('#B88A5B', 4))
    filled(c, oval(560, 960, 420, 60), '#7A3B5A', lw=4)  # rug
    # doorway to kitchen
    filled(c, rrect(1240, 140, 560, 640, 10), '#F7E6C4', off=(20, 0))
    c.drawRect(skia.Rect.MakeXYWH(1240, 640, 560, 140), P('#B07A52'))
    c.drawLine(1240, 640, 1800, 640, P(INK, 5))
    c.drawRect(skia.Rect.MakeXYWH(1222, 130, 596, 660), P('#7A4A2E', 22)); c.drawRect(skia.Rect.MakeXYWH(1222, 130, 596, 660), P(INK, 4))
    # photo frames
    for i, (x, y) in enumerate([(120, 160), (300, 120)]):
        filled(c, rrect(x, y, 130, 150, 6), '#E9C46A', lw=4); c.drawRect(skia.Rect.MakeXYWH(x + 14, y + 14, 102, 122), P('#BFD9E6'))
        filled(c, oval(x + 65, y + 70, 24, 28), '#C98B62', lw=3)

def draw_office(c):
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C('#DDE9F5'), C('#B9CFE6')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    filled(c, rrect(160, 140, 640, 360, 10), '#FFFFFF', lw=5, off=(10, 10))
    for k in range(4): c.drawLine(210, 220 + k * 70, 540 + k * 40, 220 + k * 70, P('#7FA3C7', 8))
    c.drawPath(poly([(560, 440), (640, 330), (700, 380), (770, 260)], False), P('#E2533C', 8))
    c.drawRect(skia.Rect.MakeXYWH(0, 820, W, 260), P('#6C7A8C')); c.drawLine(0, 820, W, 820, P(INK, 5))

def draw_bg(c, name, blur=0.0):
    img = get_bg(name)
    if blur > 0.3:
        p = skia.Paint(ImageFilter=skia.ImageFilters.Blur(blur, blur))
        c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear), p)
    else:
        c.drawImage(img, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear))

# ------------------------------------------------------------- props
def stove(c, x, y, flame=1.0, t=0, knob=0.0):
    filled(c, rrect(x - 260, y - 22, 520, 56, 16), '#2E3138', lw=5, off=(0, 10))
    for kx, kk in ((x - 170, knob), (x + 170, 0)):
        c.save(); c.translate(kx, y + 6); c.rotate(-90 * kk)
        filled(c, oval(0, 0, 20, 20), '#6B6F78', lw=4); c.drawLine(0, 0, 0, -16, P('#E9E9E9', 5)); c.restore()
    if flame > 0.02:
        for i in range(8):
            fx = x - 70 + i * 20; h = (30 + 12 * math.sin(t * 24 + i * 1.7)) * flame
            pth = skia.Path(); pth.moveTo(fx - 10, y - 22); pth.quadTo(fx, y - 22 - h * 1.7, fx + 10, y - 22); pth.close()
            c.drawPath(pth, P('#2F6BFF', a=235)); c.drawPath(pth, P('#7FC4FF', a=120, blur=6))
            pth2 = skia.Path(); pth2.moveTo(fx - 5, y - 22); pth2.quadTo(fx, y - 22 - h, fx + 5, y - 22); pth2.close()
            c.drawPath(pth2, P('#D6F1FF', a=230))

def phone_body(c, x, y, w, h, glow=0.0, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot)
    if glow > 0: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 - 14, -h / 2 - 14, w + 28, h + 28), 52, 52), P('#5CF2C3', a=130 * glow, blur=36))
    filled(c, rrect(-w / 2, -h / 2, w, h, 44), '#1A1C22', lw=6, off=(0, 0), sh=False)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 4, -h / 2 + 4, w - 8, h - 8), 40, 40), P('#3A3D46', 3))
    c.restore()

def phone_ui(c, x, y, w, h, t, mode='listen', count=0, alert=0.0, offline=False, badge=True):
    c.save(); c.translate(x - w / 2 + 16, y - h / 2 + 16); sw, sh_ = w - 32, h - 32
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeWH(sw, sh_), 32, 32), skia.ClipOp.kIntersect, True)
    flash = alert > 0.5 and (int(t * 4) % 2 == 0)
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, sh_)],
                                       [C('#4A0F18' if flash else '#0E1734'), C('#1E0A10' if flash else '#152A4F')])
    c.drawRect(skia.Rect.MakeWH(sw, sh_), skia.Paint(Shader=g))
    k = sw / 300; c.scale(k, k)
    c.drawCircle(150, 8, 6, P('#000000'))
    text(c, '9:41', 26, 30, 15, '#FFFFFF', 600, align='l')
    if offline: text(c, '✈', 276, 31, 16, '#FFFFFF', 600, font=FONT[600]) if False else c.drawPath(_plane(270, 22, 0.6), P('#FFFFFF'))
    text(c, 'RasoiSense', 150, 72, 30, '#FFFFFF', 700)
    if badge:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(78, 86, 144, 28), 14, 14), P('#5CF2C3', a=40))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(78, 86, 144, 28), 14, 14), P('#5CF2C3', 2.5))
        c.drawCircle(96, 100, 5, P('#5CF2C3', a=150 + 100 * math.sin(t * 6)))
        text(c, 'NPU · ON-DEVICE', 158, 106, 14, '#5CF2C3', 600)
    if mode == 'listen':
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(20, 136, 260, 140), 22, 22), P('#FFFFFF', a=18))
        for i in range(26):
            v = abs(math.sin(t * 7 + i * 0.6)) * (0.3 + 0.7 * abs(math.sin(t * 2.1 + i * 1.3)))
            bh = 8 + 80 * v
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(32 + i * 9.4, 206 - bh / 2, 5, bh), 3, 3), P('#5CF2C3'))
        text(c, 'Pressure cooker', 150, 312, 18, '#9DB3E8', 500)
        text(c, f'Whistle {count} of 3', 150, 352, 34, '#FFFFFF', 700)
        for i in range(3):
            filled(c, oval(105 + i * 45, 392, 15, 15), '#5CF2C3' if i < count else '#2A3A66', lw=0)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(20, 430, 260, 70), 18, 18), P('#FFFFFF', a=18))
        text(c, 'Salt · 2 shakes · 8s ago', 150, 472, 17, '#FFD27A', 600)
    elif mode == 'alert':
        tri = poly([(150, 150), (215, 262), (85, 262)]); c.drawPath(tri, P('#FF5D5D')); text(c, '!', 150, 252, 72, '#3B0F16', 700)
        text(c, 'Flame on · 4 min', 150, 320, 28, '#FFFFFF', 700)
        text(c, 'Nobody in kitchen', 150, 356, 19, '#FFC1C1', 500)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(40, 390, 220, 52), 26, 26), P('#5CF2C3'))
        text(c, 'Alerting Rohan', 150, 424, 20, '#0E1734', 700)
    c.restore()

def _plane(x, y, s):
    p = poly([(x - 10 * s, y), (x + 14 * s, y - 2 * s), (x + 14 * s, y + 2 * s)])
    p.addPath(poly([(x, y), (x - 6 * s, y - 12 * s), (x - 2 * s, y - 12 * s), (x + 6 * s, y)]))
    p.addPath(poly([(x, y), (x - 6 * s, y + 12 * s), (x - 2 * s, y + 12 * s), (x + 6 * s, y)]))
    return p

def laptop(c, x, y, s, t, mouth, e, look=(0, 0)):
    c.save(); c.translate(x, y); c.scale(s, s)
    filled(c, rrect(-250, -330, 500, 320, 22), '#3B404C', lw=6, off=(0, 10))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(-232, -312, 464, 284))
    c.drawRect(skia.Rect.MakeXYWH(-232, -312, 464, 284), P('#CFDCE8'))
    boss(c, 0, -20, t, e, mouth=mouth, s=0.62, look=look, blink=blinkf(t, 3))
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-232, -60, 464, 32), P('#000000', a=110))
    text(c, 'Q4 Review · 47 participants', 0, -38, 18, '#FFFFFF', 600)
    filled(c, rrect(-290, -14, 580, 30, 12), '#AEB6C2', lw=5)
    c.restore()

def burst(c, x, y, r, n=14, col='#FFE27A', rot=0):
    p = skia.Path()
    for i in range(n * 2):
        a = math.pi * i / n + rot; rr = r if i % 2 == 0 else r * 0.64
        (p.moveTo if i == 0 else p.lineTo)(x + rr * math.cos(a), y + rr * math.sin(a))
    p.close(); filled(c, p, col, lw=6, off=(8, 8))

def counter_pop(c, x, y, n, age):
    if age < 0 or age > 1.6: return
    sc = ease_back(age / 0.3, 2.4) * (1 - ease_in((age - 1.2) / 0.4))
    c.save(); c.translate(x, y); c.scale(sc, sc); c.rotate(-8)
    burst(c, 0, 0, 100, 12, '#FFE27A', age)
    text(c, str(n), 0, 36, 100, INK, 700)
    c.restore()

def speedlines(c, cx, cy, t, a=1.0, col='#FFFFFF'):
    rnd = random.Random(int(t * 12))
    for i in range(40):
        ang = rnd.random() * math.tau; r0 = 420 + rnd.random() * 200
        pth = poly([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang + 0.012) * 1400, cy + math.sin(ang + 0.012) * 1400),
                    (cx + math.cos(ang - 0.012) * 1400, cy + math.sin(ang - 0.012) * 1400)])
        c.drawPath(pth, P(col, a=110 * a))

def logo(c, x, y, s, a=255):
    c.save(); c.translate(x, y); c.scale(s, s)
    text(c, 'RasoiSense', 0, 0, 160, '#FFFFFF', 700, a=a, stroke=(INK, 22), font=BALOO, shadow=True)
    text(c, "your kitchen's third umpire", 0, 76, 50, '#FFE27A', 600, a=a, stroke=(INK, 12))
    c.restore()

def caption(c, t):
    cur = None
    for k, st in T.items():
        if k in CAP and st - 0.05 <= t < st + DUR[k] + 0.3: cur = (k, st)
    if not cur: return
    k, st = cur; s = CAP[k]
    a = 255 * clamp((t - st + 0.05) / 0.12) * clamp((st + DUR[k] + 0.3 - t) / 0.2)
    if len(s) > 62:
        import re
        parts = [p.strip() for p in re.split(r'(?<=[.?!])\s+', s) if p.strip()]
        chunks = []
        for p in parts:
            if chunks and len(chunks[-1]) + len(p) + 1 <= 62: chunks[-1] += ' ' + p
            else: chunks.append(p)
        tot = sum(len(x) for x in chunks); acc = 0; s = chunks[-1]
        for x in chunks:
            acc += len(x)
            if t < st + DUR[k] * acc / tot: s = x; break
    f = skia.Font(FONT[600], 44); wdt = f.measureText(s)
    if wdt > 1640:
        f = skia.Font(FONT[600], 44 * 1640 / wdt); wdt = 1640
    sz = f.getSize()
    text(c, s, W / 2, 1030, sz, '#FFFFFF', 600, a=a, stroke=('#1B1020', sz * 0.22))

# ------------------------------------------------------------- camera
def camera(t):
    """returns (cx, cy, zoom, bgblur, scene)"""
    def shot(t0, cx, cy, z, push=0.0, dur=3.0):
        return (cx, cy, z * (1 + push * clamp((t - t0) / dur)))
    if t < T['mom_in']: return (*shot(0, 960, 560, 1.0, 0.08, T['mom_in']), 0, 'kitchen')
    if t < T['r01'] - 0.05: return (960, 540, 1, 0, 'mom')
    if t < T['w1']: return (*shot(T['r01'], 1250, 470, 1.9, 0.05), 4, 'kitchen')
    if t < T['r01b'] - 0.1: return (*shot(T['w1'], 600, 520, 1.75, 0.12, 1.0), 5, 'kitchen')
    if t < T['lap']: return (*shot(T['r01b'], 1250, 470, 1.9), 4, 'kitchen')
    if t < T['b01']: return (*shot(T['lap'], 1120, 560, 1.25), 0, 'kitchen')
    if t < T['r02'] - 0.05: return (960, 540, 1, 0, 'boss')
    if t < T['w2']: return (*shot(T['r02'], 1250, 470, 2.0, 0.08), 5, 'kitchen')
    if t < T['w2f']: return (*shot(T['w2'], 600, 520, 1.75, 0.12, 1.0), 5, 'kitchen')
    if t < T['r03']: return (*shot(T['w2f'], 1550, 280, 2.6, 0.1, 1.0), 0, 'kitchen')
    if t < T['infl']: return (*shot(T['r03'], 1250, 470, 1.9, 0.06), 4, 'kitchen')
    if t < T['noir']: return (*shot(T['infl'], 960, 560, 1.0, 0.06), 0, 'kitchen')
    if t < T['r04']: return (*shot(T['noir'], 1250, 500, 1.5, 0.15, DUR['n03']), 3, 'noir')
    if t < T['scr']:
        k = ease_io((t - T['r04']) / max(0.1, DUR['r04']))
        return (1250, lerp(430, 345, k), lerp(2.2, 4.2, k), 6, 'noir')
    if t < T['w3']: return (*shot(T['phone'], 930, 560, 1.3, 0.05), 2, 'kitchen')
    if t < T['r05'] - 0.05: return (*shot(T['w3'], 760, 600, 1.4, 0.05), 2, 'kitchen')
    if t < T['ump']: return (*shot(T['r05'], 1250, 470, 2.0, 0.06), 5, 'kitchen')
    if t < T['r06']: return (960, 540, 1, 0, 'umpire')
    if t < T['mont']: return (*shot(T['r06'], 960, 560, 1.05, 0.04), 0, 'kitchen')
    if t < T['cmp']: return (960, 540, 1, 0, 'montage')
    if t < T['tbl']: return (*shot(T['cmp'], 1250, 470, 1.9, 0.06), 4, 'kitchen')
    if t < T['nani']: return (960, 540, 1, 0, 'compare')
    if T['n06'] + 0.9 <= t < T['n06'] + 2.1: return (960, 540, 1, 0, 'tv')
    if t < T['alert']: return (*shot(T['nani'], 900, 560, 1.0, 0.07, DUR['n06'] + 0.4), 0, 'living')
    if t < T['ping']: return (960, 540, 1, 0, 'alertphone')
    if t < T['g01']: return (*shot(T['ping'], 960, 470, 1.6, 0.06), 4, 'office')
    if t < T['out']: return (*shot(T['g01'], 560, 380, 2.0, 0.06), 4, 'living')
    if t < T['momend']: return (960, 540, 1, 0, 'outro')
    if t < T['r08'] - 0.05: return (960, 540, 1, 0, 'momend')
    return (*shot(T['r08'], 1250, 440, 2.4, 0.1, 0.6), 6, 'kitchen')

# ------------------------------------------------------------- world: kitchen
def kitchen_world(c, t, noir=False, blur=0):
    draw_bg(c, 'noir' if noir else 'kitchen', blur)
    # chintu state
    jig = 0; infl = 0; helm = 0; steam = 0.25; glow = 0
    for ws in (T['w1'], T['w2'], T['w3']):
        if ws <= t < ws + 1.4: jig, steam = 1, 1
    if T['w2f'] <= t < T['w2f'] + 1.0: jig = max(jig, 0.3)
    if T['infl'] <= t < T['w3']:
        infl = tw(t, T['infl'], T['infl'] + 2.2, 0, 1, ease_out) + 0.04 * math.sin(t * 18); jig = max(jig, 0.5); steam = 1
        helm = clamp((t - T['infl'] - 1.0) / 0.5); glow = clamp((t - T['infl']) / 2)
    if T['w3'] <= t < T['knob'] + 1.5:
        infl = 1 - ease_el((t - T['knob']) / 1.4) if t > T['knob'] else 1; helm = 1 if t < T['knob'] + 0.6 else clamp(1 - (t - T['knob'] - 0.6) / 0.4)
        glow = 0.6 * infl
    ce = emo_at(EM_C, t)
    cy = 760 - (26 * abs(math.sin(t * 15)) if jig > 0.6 else 0)
    flame = 0.0 if t >= T['knob'] else 1.0
    kn = clamp((t - T['knob'] + 0.3) / 0.3) if t < T['out'] else 1
    stove(c, 600, 772, flame, t, knob=kn)
    chintu(c, 600, cy, t, ce, s=0.9, inflate=infl, jiggle=jig, helmet=helm, steam=steam, glow=glow,
           mouth=(0.0, .5), look=(0.8, -0.2) if T['r01'] < t < T['noir'] else (0, 0), blink=blinkf(t, 2))
    # counter pops
    counter_pop(c, 600, 300, 1, t - T['r01b'])
    if T['r03'] <= t < T['r03'] + DUR['r03']:
        for k in range(3):
            text(c, '?', 1060 + k * 70, 340 - 16 * math.sin(t * 6 + k), 96 + 12 * k, '#FFFFFF', 700, stroke=(INK, 12))
    # laptop
    if T['lap'] <= t < T['w2'] + 0.3:
        k = ease_back((t - T['lap']) / 0.45)
        laptop(c, 980 + 600 * (1 - k), 770, 0.72, t, lip('b', t), emo_at(EM_B, t))
    # rohan
    re = emo_at(EM_R, t); look = (0.2, 0); arms = None; hold = 'ladle'; tilt = 0; bob = 0
    if t < T['mom_in']: arms = {'r': (40, -60, 'fist')}; tilt = 4 * math.sin(t * 3); bob = 6 * abs(math.sin(t * 3))
    elif t < T['w1']: arms = {'l': (150, 40, 'open'), 'r': (40, -60, 'fist')}; look = (0.9, -0.3); tilt = -4 + 6 * abs(math.sin(t * 5)) if speaking('r01', t) else -4
    elif t < T['lap']: look = (-1, 0.1); arms = {'l': (-20, 15, 'open'), 'r': (160, 20, 'thumb')} if t > T['r01b'] else None
    elif t < T['w2']: arms = {'l': (-120, 60, 'open'), 'r': (120, -60, 'open')}; look = (-0.6, 0.3); hold = None
    elif t < T['infl']:
        hold = None; arms = {'l': (-165, 25 * math.sin(t * 5), 'open'), 'r': (165, -25 * math.sin(t * 5), 'open')}
        look = (-1, -0.4) if int((t - T['w2']) * 1.6) % 2 == 0 else (1, -0.4); tilt = 10 * math.sin(t * 4)
    elif t < T['noir']: hold = None; look = (-1, 0); arms = {'l': (-40, 30, 'open'), 'r': (40, -30, 'open')}; bob = 8 * math.sin(t * 30)
    elif t < T['scr']: hold = 'salt'; arms = {'r': (165, 18, 'fist')}; look = (0.4, -0.5)
    elif t < T['r05']: hold = None; look = (-0.4, 0.2)
    elif t < T['ump']: hold = 'salt'; arms = {'r': (160, 15, 'fist')}; look = (-0.8, 0.2)
    else:
        hold = None; look = (-0.2, 0)
        if T['r06'] <= t < T['mont']: arms = {'l': (-170, 10 * math.sin(t * 9), 'fist'), 'r': (170, -10 * math.sin(t * 9), 'fist')}; bob = -30 * abs(math.sin(t * 7))
    if T['r08'] - 0.05 <= t: hold = None; arms = {'l': (-150, 70, 'open'), 'r': (150, -70, 'open')}; look = (0, 0.5)
    rohan(c, 1250, 900, t, re, mouth=lip('r', t), look=look, s=1.0, tilt=tilt, bob=bob, arms=arms, hold=hold, blink=blinkf(t, 1))
    counter_front(c)
    stove(c, 600, 772, flame, t, knob=kn)  # stove front (keeps flames over counter)
    chintu(c, 600, cy, t, ce, s=0.9, inflate=infl, jiggle=jig, helmet=helm, steam=steam, glow=glow, mouth=(0, .5),
           look=(0.8, -0.2) if T['r01'] < t < T['noir'] else (0, 0), blink=blinkf(t, 2))
    # phone on stand
    if t >= T['phone']:
        py = tw(t, T['phone'], T['phone'] + 0.6, 1400, 560, ease_back)
        filled(c, rrect(870, 750, 120, 26, 8), '#555A66', lw=4)
        phone_body(c, 930, py, 230, 400, glow=0.5 + 0.3 * math.sin(t * 3))
        cnt = 2 if t < T['w3'] + 0.6 else 3
        phone_ui(c, 930, py, 230, 400, t, mode='listen', count=cnt)
        if speaking('s01', t) or speaking('s03', t):
            for k in range(3):
                r = 40 + ((t * 130 + k * 45) % 130)
                c.drawArc(skia.Rect.MakeLTRB(1045 - r, py - 170 - r, 1045 + r, py - 170 + r), -60, 120, False, P('#5CF2C3', 7, a=255 * (1 - (r - 40) / 130)))
    # confetti on celebration
    if T['r06'] <= t < T['mont']:
        rnd = random.Random(7)
        for i in range(70):
            x0 = rnd.random() * W; sp = 300 + rnd.random() * 300; ph = rnd.random()
            y = -50 + ((t - T['r06']) * sp + ph * 400) % 1200
            c.save(); c.translate(x0 + 30 * math.sin(t * 3 + i), y); c.rotate(t * 200 + i * 40)
            c.drawRect(skia.Rect.MakeXYWH(-8, -4, 16, 8), P(['#FF5D5D', '#FFE27A', '#5CF2C3', '#6FA8FF'][i % 4])); c.restore()
    if noir:
        dk = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(1250, 400), 900,
              [C('#0B0A1E', 0), C('#0B0A1E', 0), C('#0B0A1E', 200), C('#0B0A1E', 225)], [0, 0.26, 0.5, 1]))
        c.drawRect(skia.Rect.MakeXYWH(-2000, -2000, 6000, 6000), dk)
        sp = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(1250, 400), 300, [C('#FFF3C9', 60), C('#FFF3C9', 0)]))
        c.drawCircle(1250, 400, 300, sp)
        rnd = random.Random(int(t * 20))
        for k in range(60):
            rx = rnd.random() * W; ry = rnd.random() * H
            c.drawLine(rx, ry, rx - 10, ry + 46, P('#BFD7FF', 2.5, a=90))

# ------------------------------------------------------------- full-screen scenes
def scene_mom(c, t, ending=False):
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(W, H)], [C('#2A1B3D'), C('#43264F')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    t0 = T['momend'] if ending else T['mom_in']
    k = ease_back((t - t0) / 0.35)
    c.save(); c.translate(W / 2, H / 2 + 700 * (1 - k)); c.rotate(-3 * (1 - k))
    phone_body(c, 0, 0, 640, 1040)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-304, -504, 608, 1008), 40, 40), skia.ClipOp.kIntersect, True)
    c.drawRect(skia.Rect.MakeXYWH(-304, -504, 608, 1008), P('#F6CFDA'))
    # mom's kitchen behind her
    for i in range(6): c.drawRect(skia.Rect.MakeXYWH(-304 + i * 110, -380, 90, 140), P('#E9B3C4'))
    me = emo_at(EM_M, t)
    shake = 6 * math.sin(t * 40) if (speaking('m01', t) and me['vein'] > 0.5) else 0
    nod = 10 * math.sin((t - T['momend']) * 9) if ending and t < T['m02'] + DUR['m02'] * 0.4 else 0
    three = 0 if ending else clamp((t - T['m01'] - 0.4) / 0.4)
    mom(c, shake, 320 + nod, t, me, mouth=lip('m', t), look=(0, 0.1), s=1.45, tilt=(-6 if ending and t > T['m02'] + DUR['m02'] * 0.45 else 0),
        hand_three=three, blink=blinkf(t, 4))
    if ending and t > T['m02'] + DUR['m02'] * 0.45:
        for kk in range(2):  # eyebrow-wiggle sparkles
            a = abs(math.sin(t * 8 + kk))
            text(c, '✦', -150 + kk * 300, -260, 60, '#FFFFFF', 600, a=255 * a, font=FONT[600]) if False else c.drawCircle(-170 + kk * 340, -260, 10 * a, P('#FFFFFF'))
    c.restore()
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-200, -480, 400, 60), 30, 30), P('#000000', a=120))
    text(c, 'Maa  ·  video call', 0, -440, 30, '#FFFFFF', 600)
    for i, col in enumerate(['#FF4B4B', '#4A4A55', '#4A4A55']):
        c.drawCircle(-110 + i * 110, 430, 38, P(col)); c.drawCircle(-110 + i * 110, 430, 38, P('#FFFFFF', 3, a=120))
    c.restore()
    if not ending and speaking('m01', t):
        a = clamp((t - T['m01'] - 0.6) / 0.3)
        c.save(); c.translate(1560, 330); c.scale(ease_back(a), ease_back(a)); c.rotate(10)
        burst(c, 0, 0, 170, 14, '#FF5D5D', t)
        text(c, '3', 0, 64, 190, '#FFFFFF', 700, stroke=(INK, 14)); c.restore()
        text(c, 'TEEN SEETI!', 380, 330, 84, '#FFE27A', 700, stroke=(INK, 14), a=255 * a)

def scene_boss(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), P('#1E222B'))
    c.save(); c.translate(W / 2, H / 2)
    filled(c, rrect(-880, -480, 1760, 900, 26), '#2A2F3A', lw=6, off=(0, 0), sh=False)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(-860, -460, 1720, 860))
    c.drawRect(skia.Rect.MakeXYWH(-860, -460, 1720, 860), P('#CFDCE8'))
    filled(c, rrect(-700, -380, 360, 260, 8), '#FFFFFF', lw=4)  # whiteboard behind
    c.drawPath(poly([(-670, -160), (-600, -250), (-540, -210), (-470, -330)], False), P('#2F9C5A', 8))
    be = emo_at(EM_B, t)
    lean = 0.04 * clamp((t - T['b01']) / DUR['b01'])
    boss(c, 0, 360, t, be, mouth=lip('b', t), s=2.0 * (1 + lean), look=(0, 0.1), blink=blinkf(t, 3))
    c.restore()
    for i, (lab, col) in enumerate([('Rohan', '#FF4B4B'), ('Priya', '#3B3F4A'), ('Sid', '#3B3F4A'), ('+44', '#3B3F4A')]):
        x = 520 + i * 0 if False else 560
        y = -420 + i * 120
        filled(c, rrect(560, y, 280, 104, 14), '#3B3F4A', lw=0, sh=False)
        text(c, lab, 700, y + 64, 30, '#FFFFFF', 600)
        if i == 0:
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(560, y, 280, 104), 14, 14), P('#FFB547', 5))
            mic = 'MUTED'; text(c, mic, 700, y + 96, 18, '#FF6B6B', 700)
    c.restore()

def scene_umpire(c, t):
    g = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, H)], [C('#0B1A3A'), C('#06102A')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    k = ease_out((t - T['ump']) / 0.4)
    c.save(); c.translate(0, 120 * (1 - k))
    filled(c, rrect(70, 60, 1780, 130, 20), '#12306A', lw=0, sh=False)
    c.drawRect(skia.Rect.MakeXYWH(70, 180, 1780, 10), P('#FFE27A'))
    text(c, 'THIRD UMPIRE', 130, 150, 76, '#FFE27A', 700, align='l')
    text(c, 'DECISION REVIEW · KITCHEN', 1800, 145, 36, '#FFFFFF', 500, align='r')
    # replay window
    rx, ry, rw, rh = 160, 250, 1000, 640
    filled(c, rrect(rx - 10, ry - 10, rw + 20, rh + 20, 16), '#F7E6C4', lw=6, sh=False)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(rx, ry, rw, rh))
    c.drawRect(skia.Rect.MakeXYWH(rx, ry, rw, rh), P('#F2D3A2'))
    # dal pot + hand shaking salt, slow-mo
    filled(c, rrect(rx + 300, ry + 430, 420, 230, 40), '#C9CFD6', off=(14, 10))
    c.drawOval(skia.Rect.MakeLTRB(rx + 310, ry + 410, rx + 710, ry + 470), P('#E8B53A')); c.drawOval(skia.Rect.MakeLTRB(rx + 310, ry + 410, rx + 710, ry + 470), P(INK, 5))
    ph = (t - T['s02']) * 0.6
    shk = 40 * math.sin(ph * 9) if 0 < ph < 1.1 else 0
    c.save(); c.translate(rx + 520, ry + 170 + shk); c.rotate(160)
    salt_shaker(c, 0, 0, t); c.restore()
    hand(c, rx + 520, ry + 100 + shk, 180, R_SKIN, s=1.6, pose='fist')
    rnd = random.Random(3)
    for i in range(40):
        if 0 < ph < 1.4:
            gy = ry + 220 + ((ph * 380 + rnd.random() * 200) % 220)
            c.drawCircle(rx + 470 + rnd.random() * 100, gy, 5, P('#FFFFFF'))
    c.restore()
    c.drawRect(skia.Rect.MakeXYWH(rx, ry, rw, rh), P('#FFE27A', 6))
    text(c, '◉ REPLAY  0.25x', rx + 30, ry + 54, 36, '#FF5D5D', 700, align='l') if False else text(c, 'REPLAY  0.25x', rx + 30, ry + 56, 38, '#FF5D5D', 700, align='l')
    tl = clamp((t - T['s02']) / max(0.1, T['stamp'] - T['s02']))
    c.drawRect(skia.Rect.MakeXYWH(rx + 30, ry + rh - 40, (rw - 60) * tl, 12), P('#FFE27A'))
    # right panel
    text(c, 'SALT', 1510, 340, 64, '#FFFFFF', 700)
    if t < T['stamp']:
        dots = '.' * (int(t * 4) % 4)
        text(c, 'CHECKING' + dots, 1510, 520, 54, '#9DB3E8', 700)
    else:
        sc = ease_back((t - T['stamp']) / 0.25, 3)
        c.save(); c.translate(1510, 520); c.scale(sc, sc); c.rotate(-7)
        filled(c, rrect(-250, -90, 500, 160, 24), '#21C16B', lw=7, off=(8, 8))
        text(c, 'ADDED', 0, 30, 110, '#FFFFFF', 700); c.restore()
        a = 255 * clamp((t - T['stamp'] - 0.4) / 0.3)
        text(c, '2 shakes · 8 sec ago', 1510, 700, 44, '#FFFFFF', 600, a=a)
        text(c, "Don't add more!", 1510, 780, 48, '#FFE27A', 700, a=a)
    c.restore()

def scene_montage(c, t):
    scene_explain(c, t)

def icon(c, k, t):
    if k == 0:
        c.save(); c.scale(0.4, 0.4); c.translate(0, 120)
        filled(c, rrect(-140, -230, 280, 230, 60), '#D7DCE2', lw=10); filled(c, rrect(-18, -300, 36, 70, 10), '#3F434C', lw=8)
        c.restore()
        for kk in range(3):
            r = 60 + ((t * 80 + kk * 30) % 90)
            c.drawArc(skia.Rect.MakeLTRB(-r, -r - 40, r, r - 40), -130, 80, False, P(INK, 7, a=255 * (1 - (r - 60) / 90)))
    elif k == 1:
        filled(c, rrect(-70, -20, 140, 100, 24), '#BFC6CF', lw=5)
        for kk in range(5): filled(c, oval(-56 + kk * 28, -22 - 14 * abs(math.sin(t * 6 + kk)), 22, 20), '#FFFFFF', lw=4)
    elif k == 2:
        for i in range(5):
            h = 60 + 26 * math.sin(t * 15 + i)
            pth = poly([(-64 + i * 32 - 15, 50), (-64 + i * 32, 50 - h * 1.4), (-64 + i * 32 + 15, 50)])
            c.drawPath(pth, P('#2F6BFF'))
    else:
        c.drawPath(_plane(0, 0, 6), P(INK))

def scene_living(c, t, blur=0):
    draw_bg(c, 'living', blur)
    # TV light on Nani
    c.drawCircle(560, 560, 420, P('#B05AFF', a=40 + 20 * math.sin(t * 7), blur=60))
    # sofa
    filled(c, rrect(150, 620, 820, 300, 70), '#C2593F', off=(16, 12))
    filled(c, rrect(100, 580, 140, 360, 60), '#A9452F', off=(10, 10)); filled(c, rrect(880, 580, 140, 360, 60), '#A9452F', off=(10, 10))
    ne = emo_at(EM_N, t)
    arm_r = (150, 40, 'open') if t >= T['g01'] else (20, -20, 'open')
    nani(c, 560, 830, t, ne, mouth=lip('g', t), look=(0, -0.3) if t < T['g01'] else (0.8, 0), s=0.95, arm_r=arm_r,
         tilt=-6 if t >= T['g01'] else 2 * math.sin(t), blink=False if t < T['g01'] else blinkf(t, 5))
    filled(c, rrect(150, 800, 820, 150, 50), '#D06A4E', off=(10, 10))
    # kitchen through doorway
    stove(c, 1500, 640, 1.0 if t < T['g01'] + DUR['g01'] * 0.8 else 0, t)
    filled(c, rrect(1410, 520, 180, 110, 24), '#B8BFC8', off=(10, 8))
    for i in range(4):
        ph = (t * 0.8 + i / 4) % 1
        c.drawCircle(1500 + 20 * math.sin(i + t), 500 - ph * 180, 18 + ph * 30, P('#FFFFFF', a=150 * (1 - ph), blur=6))
    al = 1.0 if t >= T['alert'] else 0.0
    phone_body(c, 1700, 470, 150, 260, glow=al)
    phone_ui(c, 1700, 470, 150, 260, t, mode='alert' if al else 'listen', alert=al, badge=False)

def scene_tv(c, t):
    c.drawRect(skia.Rect.MakeWH(W, H), P('#141016'))
    filled(c, rrect(120, 60, 1680, 960, 40), '#202229', lw=8, sh=False)
    c.save(); c.clipRect(skia.Rect.MakeXYWH(160, 100, 1600, 880))
    c.drawRect(skia.Rect.MakeXYWH(160, 100, 1600, 880), P('#7A1E3A'))
    for k in range(10):
        a0 = k * 0.63 + t * 0.4
        c.drawPath(poly([(960, 540), (960 + 1400 * math.cos(a0), 540 + 1400 * math.sin(a0)), (960 + 1400 * math.cos(a0 + 0.25), 540 + 1400 * math.sin(a0 + 0.25))]), P('#9A2A4C'))
    tz = clamp((t - T['n06'] - 0.9) / 1.0)
    c.translate(960, 600); zz = 1 + 1.2 * ease_in(tz); c.scale(zz, zz)
    filled(c, oval(0, 10, 220, 260), '#E0A97E', lw=7)
    filled(c, rrect(-240, -280, 480, 120, 60), '#2A1610', lw=6)
    for sd in (-1, 1):
        c.drawOval(skia.Rect.MakeLTRB(sd * 85 - 45, -40, sd * 85 + 45, 34), P('#FFFFFF')); c.drawOval(skia.Rect.MakeLTRB(sd * 85 - 45, -40, sd * 85 + 45, 34), P(INK, 5))
        c.drawCircle(sd * 85 + 22 * math.sin(t * 9), 0, 20, P(INK))
        c.drawLine(sd * 140, -90, sd * 30, -66, P(INK, 16))
    c.drawPath(poly([(-60, 140), (60, 140)], False), P(INK, 10))
    c.restore()
    for k in range(3):
        if tz * 3 > k:
            c.save(); c.translate(420 + k * 540, 260 + 60 * k); c.rotate(-8 + 8 * k)
            text(c, 'DHAN!', 0, 0, 150, '#FFE27A', 700, stroke=(INK, 18), font=BALOO); c.restore()
    text(c, 'SAAS BHI KABHI CHEF THI  ·  Ep. 2,847', 960, 940, 40, '#FFFFFF', 600, stroke=(INK, 8))

def scene_alertphone(c, t):
    flash = int(t * 4) % 2 == 0
    c.drawRect(skia.Rect.MakeWH(W, H), P('#3A0A12' if flash else '#1A0610'))
    speedlines(c, W / 2, H / 2, t, 0.5, '#FF5D5D')
    k = ease_back((t - T['alert']) / 0.35)
    c.save(); c.translate(W / 2, H / 2 + 30); c.scale(k, k)
    phone_body(c, 0, 0, 520, 900, glow=1.0)
    phone_ui(c, 0, 0, 520, 900, t, mode='alert', alert=1)
    c.restore()

def scene_office(c, t, blur=0):
    draw_bg(c, 'office', blur)
    re = emo_at(EM_R, t)
    shake = 8 * math.sin(t * 50) if t < T['r07'] + 0.3 else 0
    rohan(c, 960 + shake, 1000, t, re, mouth=lip('r', t), look=(-0.6, 0.6), s=1.0,
          arms={'l': (160, 40, 'open'), 'r': (-10, 10, 'open')}, hold='phone', blink=False)
    filled(c, rrect(0, 900, W, 200, 0), '#8B6A4E', lw=5)

def scene_outro(c, t):
    g = skia.GradientShader.MakeRadial(skia.Point(W / 2, 520), 1300, [C('#FFD873'), C('#FFB443')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    for k in range(18):
        a0 = k * math.pi / 9 + t * 0.15
        c.drawPath(poly([(960, 520), (960 + 1800 * math.cos(a0), 520 + 1800 * math.sin(a0)), (960 + 1800 * math.cos(a0 + 0.17), 520 + 1800 * math.sin(a0 + 0.17))]), P('#FFE8A8', a=120))
    chintu(c, 470, 930, t, emo_vec('happy'), s=0.95, steam=0.5, helmet=1.0, look=(0.5, 0), blink=blinkf(t, 2),
           jiggle=1 if T['out'] + 0.6 < t < T['out'] + 1.0 else 0)
    k = ease_back((t - T['out'] - 0.3) / 0.5)
    phone_body(c, 1640, 700 + 300 * (1 - k), 300, 540, glow=1)
    phone_ui(c, 1640, 700 + 300 * (1 - k), 300, 540, t, mode='listen', count=3)
    logo(c, 960, 250, ease_back((t - T['out']) / 0.6) * 1.0)
    a = 255 * clamp((t - T['n07']) / 0.5)
    text(c, 'On-device AI  ·  Works offline  ·  Family alerts', 900, 430, 42, INK, 600, a=a)

# ------------------------------------------------------------- frame
# ------------------------------------------------------------- how it works explainer
def _pop(c, cx, cy, k):
    c.save(); c.translate(cx, cy); c.scale(k, k); c.translate(-cx, -cy)

def _card(c, x, y, w, h, num, title, col, t, t0, active):
    k = ease_back((t - t0) / 0.45)
    if k <= 0.01: return False
    _pop(c, x + w / 2, y + h / 2, k * (1.0 + 0.015 * math.sin(t * 5) if active else k))
    if active:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 12, y - 12, w + 24, h + 24), 40, 40), P('#FFE27A', a=150 + 60 * math.sin(t * 6), blur=22))
    filled(c, rrect(x, y, w, h, 32), '#FFF7E8', lw=6, off=(12, 12))
    filled(c, oval(x + 52, y + 50, 34, 34), col, lw=5)
    text(c, str(num), x + 52, y + 66, 46, INK, 700, font=BALOO)
    text(c, title, x + 104, y + 68, 46, INK, 700, align='l', font=BALOO)
    return True

def _dash(c, pts, col, t, w=8):
    p = skia.Paint(AntiAlias=True, Color=C(col), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap,
                   PathEffect=skia.DashPathEffect.Make([4, 24], -t * 60))
    pth = skia.Path(); pth.moveTo(*pts[0])
    if len(pts) == 3: pth.quadTo(*pts[1], *pts[2])
    else: pth.lineTo(*pts[1])
    c.drawPath(pth, p)
    # arrow head
    (x1, y1), (x2, y2) = pts[-2], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1)
    hd = poly([(x2, y2), (x2 - 26 * math.cos(ang - 0.5), y2 - 26 * math.sin(ang - 0.5)), (x2 - 26 * math.cos(ang + 0.5), y2 - 26 * math.sin(ang + 0.5))])
    c.drawPath(hd, P(col))

def _bubble(c, x, y, w, h, s, col, tcol, size, tail='l'):
    filled(c, rrect(x, y, w, h, h / 2.2), col, lw=5, off=(6, 6))
    tx = x + 40 if tail == 'l' else x + w - 40
    c.drawPath(poly([(tx - 14, y + h - 3), (tx + 14, y + h - 3), (tx + (-22 if tail == 'l' else 22), y + h + 22)]), P(col))
    text(c, s, x + w / 2, y + h / 2 + size * 0.36, size, tcol, 700)

def scene_explain(c, t):
    g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1200, [C('#1B3A7A'), C('#0A1430')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    for gx in range(60, W, 80):
        for gy in range(60, H, 80): c.drawCircle(gx, gy, 2.2, P('#FFFFFF', a=22))
    keys = ['h01', 'h02', 'h03', 'h04', 'h05', 'h06']
    cur = None
    for k in keys:
        if t >= T[k] - 0.05: cur = k
    act = lambda k: cur == k
    # title
    ka = ease_back((t - T['mont']) / 0.5)
    _pop(c, 960, 80, ka)
    text(c, 'HOW RASOISENSE WORKS', 960, 104, 76, '#FFE27A', 700, font=BALOO, stroke=(INK, 14))
    c.restore()
    # ---------- phone on counter (centre)
    py = tw(t, T['h01'], T['h01'] + 0.7, 1300, 0, ease_back)
    c.save(); c.translate(0, py)
    filled(c, rrect(740, 820, 440, 46, 14), '#C98A4B', lw=5, off=(10, 10))
    filled(c, rrect(905, 790, 110, 34, 8), '#555A66', lw=4)
    ph_alert = 1.0 if (T['h05'] + DUR['h05'] * 0.5 <= t < T['h06']) else 0.0
    cnt = 0
    if t >= T['h02']:
        f = (t - T['h02']) / DUR['h02']; cnt = 3 if f > 0.75 else 2 if f > 0.5 else 1 if f > 0.25 else 0
    phone_body(c, 960, 555, 250, 450, glow=0.6 + 0.4 * math.sin(t * 4) if cur in ('h04',) else ph_alert)
    phone_ui(c, 960, 555, 250, 450, t, mode='alert' if ph_alert else 'listen', count=cnt, alert=ph_alert,
             offline=t >= T['h04'], badge=True)
    if T['h01'] + 1.2 <= t:
        a = 255 * clamp((t - T['h01'] - 1.2) / 0.3)
        text(c, 'Phone on the counter', 960, 915, 40, '#FFFFFF', 700, a=a, stroke=(INK, 10))
    c.restore()
    # ---------- 1 LISTENS
    x1, y1, w1, h1 = 70, 175, 600, 360
    if _card(c, x1, y1, w1, h1, 1, 'LISTENS', '#5CF2C3', t, T['h02'], act('h02')):
        # mic icon
        filled(c, rrect(x1 + 520, y1 + 22, 34, 56, 17), '#3F434C', lw=4)
        c.drawArc(skia.Rect.MakeXYWH(x1 + 507, y1 + 40, 60, 50), 0, 180, False, P(INK, 5)); c.drawLine(x1 + 537, y1 + 90, x1 + 537, y1 + 104, P(INK, 5))
        labs = ['Whistles', 'Boil-over', 'Gas hiss']
        for i in range(3):
            ki = ease_back((t - T['h02'] - DUR['h02'] * (0.22 + 0.24 * i)) / 0.4) if t < T['h03'] else 1
            if ki <= 0.01: continue
            cx = x1 + 110 + i * 190; cy = y1 + 205
            c.save(); c.translate(cx, cy); c.scale(0.62 * ki, 0.62 * ki)
            filled(c, oval(0, 0, 130, 130), ['#FFE27A', '#FFFFFF', '#FFB08A'][i], lw=7, off=(8, 8))
            icon(c, i, t); c.restore()
            text(c, labs[i], cx, y1 + 330, 34, INK, 700)
        c.restore()
        _dash(c, [(x1 + w1 + 10, y1 + 200), (790, 360), (830, 430)], '#5CF2C3', t)
    # ---------- 2 WATCHES
    x2, y2, w2, h2 = 70, 590, 600, 340
    if _card(c, x2, y2, w2, h2, 2, 'WATCHES', '#FFB08A', t, T['h03'], act('h03')):
        # camera icon
        filled(c, rrect(x2 + 500, y2 + 26, 70, 48, 10), '#3F434C', lw=4); filled(c, oval(x2 + 535, y2 + 50, 15, 15), '#9DD6FF', lw=4)
        # pot + salt
        filled(c, rrect(x2 + 50, y2 + 200, 170, 110, 22), '#BFC6CF', lw=5); filled(c, oval(x2 + 135, y2 + 202, 85, 16), '#E8A33D', lw=4)
        sh = 10 * math.sin(t * 14) if T['h03'] <= t < T['h04'] else 0
        c.save(); c.translate(x2 + 150, y2 + 150); c.rotate(140); c.scale(0.7, 0.7); salt_shaker(c, 0, 0, t, shake=sh); c.restore()
        # memory film strip
        fx = x2 + 260; fy = y2 + 130
        filled(c, rrect(fx, fy, 310, 120, 14), '#2A2D36', lw=4, off=(6, 6))
        for i in range(3):
            fr = skia.Rect.MakeXYWH(fx + 14 + i * 100, fy + 18, 84, 84)
            hl = (i == 2) and t >= T['h03'] + DUR['h03'] * 0.55
            c.drawRRect(skia.RRect.MakeRectXY(fr, 8, 8), P('#FFD27A' if hl else '#6E7A92'))
            c.drawCircle(fr.centerX(), fr.centerY() + 12, 22, P('#BFC6CF'))
            if hl: text(c, 'SALT', fr.centerX(), fr.centerY() - 10, 24, INK, 700)
        if t >= T['h03'] + DUR['h03'] * 0.55:
            text(c, 'Salt added · 8 sec ago', fx + 155, fy + 170, 32, '#2B5D8F', 700)
        c.restore()
        _dash(c, [(x2 + w2 + 10, y2 + 150), (800, 680)], '#FFB08A', t)
    # ---------- 3 THINKS (chip above phone)
    k3 = ease_back((t - T['h04']) / 0.45)
    if k3 > 0.01:
        _pop(c, 960, 205, k3 * (1.0 + 0.02 * math.sin(t * 5) if act('h04') else k3))
        if act('h04'): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(700, 140, 520, 140), 40, 40), P('#FFE27A', a=170, blur=22))
        filled(c, rrect(712, 152, 496, 116, 30), '#5CF2C3', lw=6, off=(10, 10))
        filled(c, oval(762, 210, 32, 32), '#FFF7E8', lw=5); text(c, '3', 762, 226, 46, INK, 700, font=BALOO)
        text(c, 'THINKS on the phone', 818, 204, 40, INK, 700, align='l', font=BALOO)
        text(c, 'Works with no internet', 818, 246, 30, '#0E1734', 600, align='l')
        c.drawPath(_plane(1170, 236, 1.4), P(INK))
        c.restore()
    # ---------- 4 ACTS
    x4, y4, w4, h4 = 1250, 470, 600, 460
    if _card(c, x4, y4, w4, h4, 4, 'ACTS', '#FF8A8A', t, T['h05'], act('h05')):
        filled(c, rrect(x4 + 500, y4 + 28, 30, 44, 6), '#3F434C', lw=4)
        c.drawPath(poly([(x4 + 530, y4 + 30), (x4 + 562, y4 + 12), (x4 + 562, y4 + 88), (x4 + 530, y4 + 70)]), P('#3F434C'))
        b1 = ease_back((t - T['h05'] - 0.6) / 0.4) if t < T['h06'] else 1
        if b1 > 0.01:
            _pop(c, x4 + 300, y4 + 160, b1)
            _bubble(c, x4 + 40, y4 + 112, 520, 96, '"Whistle three! Stove off."', '#5CF2C3', INK, 34)
            c.restore()
        b2 = ease_back((t - T['h05'] - DUR['h05'] * 0.5) / 0.4) if t < T['h06'] else 1
        if b2 > 0.01:
            _pop(c, x4 + 300, y4 + 330, b2)
            filled(c, rrect(x4 + 40, y4 + 250, 520, 170, 26), '#3B0F16', lw=5, off=(8, 8))
            c.drawPath(poly([(x4 + 110, y4 + 282), (x4 + 150, y4 + 350), (x4 + 70, y4 + 350)]), P('#FF5D5D'))
            text(c, '!', x4 + 110, y4 + 342, 52, '#3B0F16', 700)
            text(c, 'Flame on, nobody around', x4 + 175, y4 + 312, 30, '#FFFFFF', 700, align='l')
            text(c, 'Alert sent to family', x4 + 175, y4 + 360, 30, '#FFC1C1', 600, align='l')
            c.restore()
        c.restore()
        _dash(c, [(1100, 640), (1235, 640)], '#FF8A8A', t)
    # ---------- Fireworks cloud (online extra)
    k6 = ease_back((t - T['h06']) / 0.5)
    if k6 > 0.01:
        cx, cy = 1560, 270
        _pop(c, cx, cy, k6)
        if act('h06'): c.drawCircle(cx, cy, 230, P('#B48CFF', a=110, blur=40))
        cl = skia.Path()
        for (ox, oy, r) in [(-150, 30, 70), (-70, -30, 95), (40, -50, 105), (150, 0, 85), (60, 50, 80), (-50, 55, 80)]:
            cl.addOval(skia.Rect.MakeLTRB(cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r))
        cl = skia.Op(cl, skia.Path(), skia.kUnion_PathOp) or cl
        filled(c, cl, '#7C4DFF', lw=6, off=(10, 10))
        text(c, 'ONLINE EXTRA', cx, cy - 92, 26, '#FFE27A', 700)
        text(c, 'Fireworks AI', cx, cy - 40, 52, '#FFFFFF', 700, font=BALOO, stroke=(INK, 8))
        q = ease_back((t - T['h06'] - 1.0) / 0.4)
        if q > 0.01:
            _pop(c, cx - 70, cy + 40, q); _bubble(c, cx - 230, cy + 2, 300, 70, 'Did I add salt?', '#FFFFFF', INK, 30, 'l'); c.restore()
        r = ease_back((t - T['h06'] - 2.2) / 0.4)
        if r > 0.01:
            _pop(c, cx + 90, cy + 120, r); _bubble(c, cx - 50, cy + 88, 290, 70, 'Haan, 2 shakes!', '#5CF2C3', INK, 30, 'r'); c.restore()
        c.restore()
        _dash(c, [(1090, 330), (1200, 240), (1320, 270)], '#B48CFF', t)
        text(c, 'only when online', 1150, 425, 28, '#D9C8FF', 700, stroke=(INK, 6))



def _mark(c, x, y, ok, k):
    if k <= 0.01: return
    c.save(); c.translate(x, y); c.scale(k, k)
    filled(c, oval(0, 0, 30, 30), '#3DDC84' if ok else '#FF5D5D', lw=5, off=(5, 5))
    if ok:
        p = skia.Path(); p.moveTo(-14, 1); p.lineTo(-4, 12); p.lineTo(15, -11); c.drawPath(p, P('#FFFFFF', 7))
    else:
        c.drawLine(-11, -11, 11, 11, P('#FFFFFF', 7)); c.drawLine(11, -11, -11, 11, P('#FFFFFF', 7))
    c.restore()

def scene_compare(c, t):
    g = skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1200, [C('#24204F'), C('#0C0A22')])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    st2, d2, st3, d3 = T['w02'], DUR['w02'], T['w03'], DUR['w03']
    ka = ease_back((t - T['tbl']) / 0.45)
    _pop(c, 960, 80, ka)
    text(c, 'WHY NOT JUST ASK A CHATBOT?', 960, 100, 70, '#FFE27A', 700, font=BALOO, stroke=(INK, 14))
    c.restore()
    cols = [1040, 1340, 1650]
    # RasoiSense column highlight
    hk = clamp((t - T['tbl']) / 0.4)
    pulse = 0.5 + 0.5 * math.sin(t * 5) if t > st3 + d3 * 0.85 else 0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(1505, 150, 290, 790), 34, 34), P('#5CF2C3', a=45 * hk + 60 * pulse))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(1505, 150, 290, 790), 34, 34), P('#5CF2C3', 5, a=255 * hk))
    heads = [('Chatbot', '#B9C3E0'), ('Cooker app', '#FFE27A'), ('RasoiSense', '#5CF2C3')]
    for i, (h, col) in enumerate(heads):
        k = ease_back((t - T['tbl'] - 0.15 * i) / 0.4)
        if k <= 0.01: continue
        x = cols[i]; _pop(c, x, 215, k)
        if i == 0:
            filled(c, rrect(x - 50, 168, 100, 64, 22), '#B9C3E0', lw=5)
            c.drawPath(poly([(x - 20, 228), (x, 228), (x - 26, 248)]), P('#B9C3E0'))
            for j in range(3): c.drawCircle(x - 22 + j * 22, 200, 6, P(INK))
            text(c, 'z', x + 62, 178 - 6 * math.sin(t * 3), 30, '#FFFFFF', 700); text(c, 'z', x + 82, 156 - 6 * math.sin(t * 3 + 1), 22, '#FFFFFF', 700)
        elif i == 1:
            c.save(); c.translate(x, 205); c.scale(0.28, 0.28)
            filled(c, rrect(-140, -130, 280, 230, 60), '#D7DCE2', lw=14); filled(c, rrect(-18, -200, 36, 70, 10), '#3F434C', lw=10)
            c.restore()
        else:
            phone_body(c, x, 200, 50, 84); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 17, 166, 34, 66), 8, 8), P('#5CF2C3', a=180))
        text(c, h, x, 285, 38, col, 700, stroke=(INK, 8))
        c.restore()
    rows = [('Always listening', (0, 1, 1), st2 + d2 * WF2[0]),
            ('Warns before you ask', (0, 0, 1), st2 + d2 * WF2[1]),
            ('Remembers, with photo proof', (0, 0, 1), st2 + d2 * WF2[2]),
            ('Counts cooker whistles', (0, 1, 1), st3 + d3 * WF3[0]),
            ('Boil-over, gas left on', (0, 0, 1), st3 + d3 * WF3[1]),
            ('Works offline', (0, 1, 1), st3 + d3 * WF3[2]),
            ('Alerts your family', (0, 0, 1), st3 + d3 * WF3[3])]
    for r, (lab, oks, tr) in enumerate(rows):
        y = 360 + r * 82
        a = clamp((t - tr + 0.25) / 0.25)
        if a <= 0: continue
        c.drawLine(120, y + 41, 1790, y + 41, P('#FFFFFF', 2, a=40 * a))
        text(c, lab, 130 - 40 * (1 - a), y + 14, 44, '#FFFFFF', 700, align='l', a=255 * a, stroke=(INK, 8))
        for i, ok in enumerate(oks):
            _mark(c, cols[i], y, ok, ease_back((t - tr - 0.1 * i) / 0.35))
    ks = clamp((t - st3 - d3 - 0.1) / 0.25)
    if ks > 0:
        c.save(); c.translate(1650, 1000); c.rotate(-6); sc = 1 + 1.5 * (1 - ease_out(ks)); c.scale(sc, sc)
        filled(c, rrect(-200, -46, 400, 92, 20), '#FF5D5D', lw=6, a=255 * ks)
        text(c, 'DOES IT ALL', 0, 18, 52, '#FFFFFF', 700, font=BALOO, a=255 * ks)
        c.restore()

def frame(c, t):
    cx, cy, z, blur, sc = camera(t)
    c.save()
    shake = 0
    if T['infl'] + 1.0 <= t < T['noir']: shake = 7
    if T['stamp'] <= t < T['stamp'] + 0.25: shake = 18
    if shake: c.translate(random.uniform(-shake, shake), random.uniform(-shake, shake))
    if sc in ('kitchen', 'noir', 'living', 'office'):
        c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy)
        if sc in ('kitchen', 'noir'): kitchen_world(c, t, noir=(sc == 'noir'), blur=blur)
        elif sc == 'living': scene_living(c, t, blur)
        else: scene_office(c, t, blur)
    elif sc == 'mom': scene_mom(c, t)
    elif sc == 'momend': scene_mom(c, t, ending=True)
    elif sc == 'boss': scene_boss(c, t)
    elif sc == 'umpire': scene_umpire(c, t)
    elif sc == 'montage': scene_montage(c, t)
    elif sc == 'compare': scene_compare(c, t)
    elif sc == 'alertphone': scene_alertphone(c, t)
    elif sc == 'outro': scene_outro(c, t)
    elif sc == 'tv': scene_tv(c, t)
    c.restore()
    # whistle impact frames
    for ws in (T['w1'], T['w2'], T['w3']):
        if ws <= t < ws + 0.5: speedlines(c, W / 2, H / 2, t, 1 - (t - ws) / 0.5)
    if T['r08'] - 0.05 <= t:
        a = clamp((t - T['r08'] - 0.7) / 0.3)
        if a > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), P('#FFD873', a=255 * a))
            logo(c, 960, 470, 1.0, 255 * a)
            text(c, 'Built for iQOO phones  ·  Powered by Fireworks AI', 960, 660, 44, INK, 600, a=255 * a)
    if T['phone'] + 0.4 <= t < T['w3']:
        a = 255 * clamp((T['w3'] - t) / 0.3)
        sc = ease_back((t - T['phone'] - 0.4) / 0.5) * clamp((T['w3'] - t) / 0.3)
        c.save(); c.translate(960, 200); c.scale(sc, sc); burst(c, 0, 10, 330, 18, '#FFE27A', t * 0.3); c.restore()
        logo(c, 960, 210, sc * 0.85, a)
    for ws, word in ((T['w1'], 'SEETI!'), (T['w2'], 'SEETI!'), (T['w3'], 'SEETI!'), (T['w2f'], 'phweeet?')):
        age = t - ws
        if 0 <= age < 0.9:
            k = ease_back(age / 0.25, 2.5) * clamp((0.9 - age) / 0.2)
            c.save(); c.translate(1380 if word[0] == 'p' else 1180, 300); c.rotate(-10 if word[0] == 'S' else 8); c.scale(k, k)
            text(c, word, 0, 0, 150 if word[0] == 'S' else 110, '#FFFFFF', 700, stroke=(INK, 18), font=BALOO, shadow=True); c.restore()
    if T['ping'] <= t < T['ping'] + 2.5:
        sc = ease_back((t - T['ping']) / 0.3) * (1 - ease_in((t - T['ping'] - 2.1) / 0.4))
        c.save(); c.translate(1300, 150); c.scale(sc, sc)
        filled(c, rrect(-420, -80, 840, 160, 40), '#FFFFFF', lw=5, off=(10, 10))
        c.drawCircle(-340, 0, 40, P('#FF5D5D')); text(c, '!', -340, 18, 56, '#FFFFFF', 700)
        text(c, "Nani's kitchen: flame on 4 min", 40, -8, 40, INK, 700)
        text(c, 'RasoiSense  ·  now', 40, 46, 30, '#7A8194', 500)
        c.restore()
    caption(c, t)
    vg = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W / 2, H / 2), 1250, [C('#000000', 0), C('#000000', 0), C('#000000', 80)], [0, 0.62, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), vg)
    if t < 0.5: c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=255 * (1 - t / 0.5)))
    if t > TOTAL - 0.6: c.drawRect(skia.Rect.MakeWH(W, H), P('#000000', a=255 * clamp((t - TOTAL + 0.6) / 0.6)))

def mix_audio(path):
    sr = 48000; n = int(TOTAL * sr); out = np.zeros(n)
    def add(fn, st, gain=1.0):
        a, r = sf.read(fn)
        if a.ndim > 1: a = a.mean(1)
        if r != sr: a = np.interp(np.arange(int(len(a) * sr / r)) * r / sr, np.arange(len(a)), a)
        k = int(st * sr); m = min(len(a), n - k)
        if m > 0 and k >= 0: out[k:k + m] += gain * a[:m]
    mus, r = sf.read('sfx/music.wav')
    mus = np.interp(np.arange(int(len(mus) * sr / r)) * r / sr, np.arange(len(mus)), mus)
    mus = np.tile(mus, int(n / len(mus)) + 1)[:n]
    duck = np.ones(n)
    for k, st in T.items():
        if k in DUR and k in CAP:
            a0, a1 = int((st - 0.15) * sr), int((st + DUR[k] + 0.2) * sr); duck[max(0, a0):a1] = 0.3
    duck = np.convolve(duck, np.ones(4800) / 4800, 'same')
    mute = np.ones(n)
    for a0, a1 in [(T['noir'], T['scr']), (T['ump'], T['r06']), (T['alert'], T['r07'])]:
        mute[int(a0 * sr):int(a1 * sr)] = 0.12
    mute = np.convolve(mute, np.ones(9600) / 9600, 'same')
    out += 0.42 * mus * duck * mute
    vo = np.zeros(n)
    for k, st in T.items():
        if k in DUR and k in CAP:
            a, r = sf.read(f'{VO}/{k}.wav'); a = a.mean(1) if a.ndim > 1 else a
            if r != sr: a = np.interp(np.arange(int(len(a) * sr / r)) * r / sr, np.arange(len(a)), a)
            a = a / (np.abs(a).max() + 1e-6) * 0.8
            i0 = int(st * sr); m = min(len(a), n - i0); vo[i0:i0 + m] += a[:m]
    out += vo
    for nm, st, g in SFX: add(f'sfx/{nm}.wav', st, g)
    out = np.tanh(out * 1.1) / np.tanh(1.1)
    out = out / max(1e-6, np.abs(out).max()) * 0.95
    sf.write(path, out, sr)

if __name__ == '__main__':
    build_lips()
    mode = sys.argv[1]
    surf = skia.Surface(W, H)
    if mode == 'times':
        print(json.dumps({k: round(v, 2) for k, v in T.items()}), 'TOTAL', round(TOTAL, 2))
    elif mode == 'stills':
        for tt in sys.argv[2:]:
            tt = float(tt) if tt[0].isdigit() else T[tt] + 0.6
            random.seed(1); c = surf.getCanvas(); c.clear(skia.ColorWHITE); frame(c, tt)
            surf.makeImageSnapshot().save(f'stills/s_{tt:05.1f}.png', skia.kPNG)
    elif mode == 'mix':
        mix_audio('mix.wav')
    elif mode == 'vchunk':
        out = sys.argv[2]; a0, a1 = float(sys.argv[3]), min(float(sys.argv[4]), TOTAL)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for f in range(int(round(a0 * FPS)), int(round(a1 * FPS))):
            random.seed(f); c = surf.getCanvas(); c.clear(skia.ColorWHITE); frame(c, f / FPS)
            ff.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        ff.stdin.close(); ff.wait(); print('done', out)
    else:
        mix_audio('mix.wav')
        out = sys.argv[2]
        a0, a1 = (float(sys.argv[3]), float(sys.argv[4])) if len(sys.argv) > 4 else (0, TOTAL)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-ss', str(a0), '-i', 'mix.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                               '-c:a', 'aac', '-b:a', '192k', '-shortest', out], stdin=subprocess.PIPE)
        for f in range(int(a0 * FPS), int(a1 * FPS)):
            random.seed(f); c = surf.getCanvas(); c.clear(skia.ColorWHITE); frame(c, f / FPS)
            ff.stdin.write(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
            if f % 300 == 0: print('frame', f, flush=True)
        ff.stdin.close(); ff.wait(); print('done')

from rig import *

def head_base(c, skin, w=100, h=112, jaw=0.9):
    pts = [(-w, -20), (-w * 0.92, -h * 0.75), (-w * 0.5, -h), (0, -h * 1.04), (w * 0.5, -h), (w * 0.92, -h * 0.75), (w, -20),
           (w * 0.88, h * 0.45), (w * 0.55 * jaw, h * 0.88), (0, h), (-w * 0.55 * jaw, h * 0.88), (-w * 0.88, h * 0.45)]
    return blob(pts)

def ears(c, skin, w=100):
    for s in (-1, 1):
        pth = oval(s * (w + 6), 4, 20, 28); filled(c, pth, skin, off=(s * 6, 6))
        c.drawArc(skia.Rect.MakeLTRB(s * (w + 6) - 9, -10, s * (w + 6) + 9, 16), 90 if s > 0 else -90, 180, False, P(shade(skin, .65), 3.5))

def limb(c, pts, width, col, outline=True):
    pth = skia.Path(); pth.moveTo(*pts[0])
    if len(pts) == 3: pth.quadTo(*pts[1], *pts[2])
    else: [pth.lineTo(*q) for q in pts[1:]]
    if outline: c.drawPath(pth, P(INK, width + 9))
    c.drawPath(pth, P(col, width))

def hand(c, x, y, ang, skin, s=1.0, pose='open'):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    if pose == 'fist':
        filled(c, rrect(-24, -20, 48, 44, 18), skin, lw=4, off=(5, 6))
        for k in range(3): c.drawLine(-16 + k * 14, -14, -16 + k * 14, -2, P(shade(skin, .6), 3))
    elif pose == 'three':
        for k, (dx, ln) in enumerate([(-12, 44), (0, 50), (12, 46)]):
            filled(c, rrect(dx - 6, -ln, 12, ln, 6), skin, lw=3.5, off=(3, 3))
        filled(c, rrect(-22, -14, 44, 38, 16), skin, lw=4, off=(5, 6))
    elif pose == 'thumb':
        filled(c, rrect(-6, -52, 14, 40, 7), skin, lw=3.5, off=(3, 3))
        filled(c, rrect(-24, -18, 48, 42, 16), skin, lw=4, off=(5, 6))
    else:
        filled(c, oval(0, 0, 26, 24), skin, lw=4, off=(5, 6))
        th = skia.Path(); th.moveTo(-18, -6); th.quadTo(-34, -20, -26, -30); c.drawPath(th, P(INK, 14)); c.drawPath(th, P(skin, 8))
    c.restore()

def arm(c, sx, sy, a1, a2, L1, L2, sleeve, skin, w=30, hand_pose='open', hand_ang=None):
    r1 = math.radians(a1); ex, ey = sx + math.sin(r1) * L1, sy + math.cos(r1) * L1
    r2 = math.radians(a1 + a2); hx, hy = ex + math.sin(r2) * L2, ey + math.cos(r2) * L2
    limb(c, [(sx, sy), (ex, ey)], w + 6, sleeve)
    limb(c, [(ex, ey), (hx, hy)], w - 4, skin)
    c.drawCircle(ex, ey, (w + 6) / 2, P(sleeve))
    hand(c, hx, hy, hand_ang if hand_ang is not None else -(a1 + a2), skin, pose=hand_pose)
    return hx, hy

# ---------------------------------------------------------------- Rohan
R_SKIN = '#C98B62'; R_HAIR = '#22140E'; R_TEE = '#2C8F8A'; R_APRON = '#F07B3F'
def rohan(c, x, y, t, e, mouth=(0, .5), look=(0, 0), s=1.0, tilt=0, bob=0, arms=None, hold=None, blink=False, body=True, squash=1.0):
    c.save(); c.translate(x, y + bob); c.scale(s, s * squash)
    breathe = 1 + 0.012 * math.sin(t * 2.2)
    if body:
        c.save(); c.scale(1, breathe)
        torso = blob([(-110, -268), (110, -268), (168, -222), (172, -60), (165, 60), (-165, 60), (-172, -60), (-168, -222)])
        filled(c, torso, R_TEE, off=(16, 10))
        ap = poly([(-70, -196), (70, -196), (96, -120), (112, 60), (-112, 60), (-96, -120)]); filled(c, ap, R_APRON, off=(12, 8))
        c.drawLine(-80, -190, -50, -262, P(INK, 9)); c.drawLine(80, -190, 50, -262, P(INK, 9))
        c.drawLine(-80, -190, -50, -262, P('#C95A26', 5)); c.drawLine(80, -190, 50, -262, P('#C95A26', 5))
        filled(c, rrect(-34, -130, 68, 46, 10), mix(R_APRON, '#ffffff', .25), lw=3.5)  # pocket
        c.restore()
        a = arms or {}
        la = a.get('l', (-20, 15, 'open')); ra = a.get('r', (20, -15, 'open'))
        hl = arm(c, -128, -218, la[0], la[1], 120, 110, R_TEE, R_SKIN, hand_pose=la[2])
        hr = arm(c, 128, -218, ra[0], ra[1], 120, 110, R_TEE, R_SKIN, hand_pose=ra[2])
        if hold == 'salt': salt_shaker(c, hr[0], hr[1] - 70, t)
        if hold == 'ladle': ladle(c, hr[0], hr[1], t)
        if hold == 'phone': mini_phone(c, hl[0], hl[1] - 60)
    # neck + head
    c.save(); c.translate(0, -262); c.rotate(tilt)
    filled(c, rrect(-30, -40, 60, 60, 10), R_SKIN, lw=4, off=(8, 0))
    c.translate(0, -125)
    ears(c, R_SKIN)
    hd = head_base(c, R_SKIN); filled(c, hd, R_SKIN, off=(14, 10), hl=True)
    # stubble
    c.save(); c.clipPath(hd, skia.ClipOp.kIntersect, True)
    c.drawOval(skia.Rect.MakeLTRB(-90, 25, 90, 150), P('#6B4630', a=55, blur=4)); c.restore()
    # hair
    hair = blob([(-104, -22), (-112, -80), (-88, -128), (-40, -150), (10, -170), (60, -158), (96, -128), (110, -70), (104, -24),
                 (86, -70), (50, -98), (10, -86), (-20, -102), (-50, -88), (-80, -70)])
    filled(c, hair, R_HAIR, off=(10, 10), sh='#140B07')
    c.drawPath(blob([(20, -150), (52, -140), (40, -128)]), P('#5A3A2A', a=150))
    face(c, t, e, mouth=mouth[0], wide=mouth[1], look=look, blink=blink, skin=R_SKIN, seed=0.1)
    c.restore()
    c.restore()

def salt_shaker(c, x, y, t, shake=0):
    c.save(); c.translate(x, y + shake)
    filled(c, rrect(-34, -50, 68, 96, 18), '#F4F1EA', off=(8, 6))
    filled(c, rrect(-38, -66, 76, 24, 10), '#B7BDC6', lw=4)
    for k in range(-1, 2): c.drawCircle(k * 14, -56, 3, P(INK))
    text(c, 'SALT', 0, 10, 22, '#2B5D8F', 700)
    c.restore()

def ladle(c, x, y, t):
    c.save(); c.translate(x, y); c.rotate(-30 + 10 * math.sin(t * 6))
    c.drawLine(0, 0, 0, -130, P(INK, 14)); c.drawLine(0, 0, 0, -130, P('#AEB6C0', 8))
    filled(c, oval(0, 20, 34, 22), '#C7CDD6', lw=4)
    c.restore()

def mini_phone(c, x, y):
    filled(c, rrect(x - 30, y - 55, 60, 110, 12), '#1D2028', lw=4)
    c.drawRect(skia.Rect.MakeXYWH(x - 24, y - 47, 48, 90), P('#5CF2C3', a=120))

# ---------------------------------------------------------------- Mom
M_SKIN = '#B9774F'
def mom(c, x, y, t, e, mouth=(0, .5), look=(0, 0), s=1.0, tilt=0, hand_three=0.0, blink=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    # saree body
    body = blob([(-150, -40), (150, -40), (190, 220), (-190, 220)]); filled(c, body, '#9C2A55', off=(14, 8))
    pallu = poly([(-150, -30), (-40, -40), (190, 200), (100, 220)]); filled(c, pallu, '#E8A33A', lw=4, off=(10, 6))
    for k in range(6): c.drawCircle(-60 + k * 40, 40 + k * 30, 6, P('#FFF1B8'))
    if hand_three > 0.01:
        hand(c, 170, 40 - 140 * ease_back(hand_three), 8, M_SKIN, s=1.3, pose='three')
    c.save(); c.rotate(tilt)
    filled(c, rrect(-26, -70, 52, 60, 10), M_SKIN, lw=4, off=(6, 0))
    c.translate(0, -170)
    # bun behind
    filled(c, oval(0, -112, 58, 44), '#1A1210', off=(8, 8))
    ears(c, M_SKIN, 96)
    for sgn in (-1, 1):  # jhumkas
        c.drawCircle(sgn * 104, 40, 10, P('#E9B93A')); c.drawCircle(sgn * 104, 40, 10, P(INK, 3))
        pth = skia.Path(); pth.addArc(skia.Rect.MakeLTRB(sgn * 104 - 14, 44, sgn * 104 + 14, 72), 0, 180); pth.close(); filled(c, pth, '#E9B93A', lw=3)
    hd = head_base(c, M_SKIN, 96, 108, 0.85); filled(c, hd, M_SKIN, off=(12, 10), hl=True)
    hair = blob([(-100, -10), (-104, -80), (-60, -124), (0, -134), (60, -124), (104, -80), (100, -10), (70, -82), (0, -100), (-70, -82)])
    filled(c, hair, '#1A1210', off=(8, 8))
    c.drawLine(0, -100, 0, -126, P('#C8102E', 5))  # sindoor
    c.drawCircle(0, -58, 8, P('#C8102E'))  # bindi
    face(c, t, e, mouth=mouth[0], wide=mouth[1], look=look, blink=blink, skin=M_SKIN, lash=True, brow_col='#1A1210', seed=0.4)
    c.restore(); c.restore()

# ---------------------------------------------------------------- Boss
B_SKIN = '#D7A07A'
def boss(c, x, y, t, e, mouth=(0, .5), look=(0, 0), s=1.0, tilt=0, blink=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    body = blob([(-160, -30), (160, -30), (200, 220), (-200, 220)]); filled(c, body, '#2F4A7A', off=(14, 8))
    filled(c, poly([(-60, -30), (60, -30), (0, 60)]), '#F2F2F2', lw=4)
    filled(c, poly([(-14, -20), (14, -20), (20, 120), (0, 150), (-20, 120)]), '#C0283A', lw=4)
    c.save(); c.rotate(tilt)
    filled(c, rrect(-30, -70, 60, 60, 10), B_SKIN, lw=4, off=(6, 0))
    c.translate(0, -170)
    ears(c, B_SKIN, 104)
    hd = head_base(c, B_SKIN, 104, 112, 1.05); filled(c, hd, B_SKIN, off=(12, 10), hl=True)
    c.drawPath(blob([(-30, -104), (10, -112), (40, -100), (0, -96)]), P('#FFFFFF', a=90))  # bald shine
    for sgn in (-1, 1): filled(c, blob([(sgn * 102, -20), (sgn * 106, -60), (sgn * 86, -66), (sgn * 90, -20)]), '#6E6E74', lw=3.5)
    face(c, t, e, mouth=mouth[0], wide=mouth[1], look=look, blink=blink, skin=B_SKIN, glasses=True, brow_col='#4A4A50', seed=0.7)
    must = blob([(-58, 46), (-30, 30), (0, 36), (30, 30), (58, 46), (30, 44), (0, 50), (-30, 44)])
    c.save(); c.translate(0, -4 + 4 * mouth[0]); filled(c, must, '#3A2A22', lw=4); c.restore()
    c.restore(); c.restore()

# ---------------------------------------------------------------- Nani
N_SKIN = '#B27C5A'
def nani(c, x, y, t, e, mouth=(0, .5), look=(0, 0), s=1.0, tilt=0, arm_r=(15, -10, 'open'), blink=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    body = blob([(-130, -230), (130, -230), (170, 60), (-170, 60)]); filled(c, body, '#3F8A5C', off=(14, 8))
    shawl = blob([(-140, -240), (140, -240), (150, -150), (0, -80), (-150, -150)]); filled(c, shawl, '#D9B44A', off=(8, 8))
    arm(c, 120, -200, arm_r[0], arm_r[1], 105, 95, '#3F8A5C', N_SKIN, hand_pose=arm_r[2])
    arm(c, -120, -200, -15, 25, 105, 95, '#3F8A5C', N_SKIN)
    c.save(); c.translate(0, -250); c.rotate(tilt)
    filled(c, rrect(-26, -36, 52, 50, 10), N_SKIN, lw=4, off=(6, 0))
    c.translate(0, -118)
    filled(c, oval(0, -108, 52, 40), '#EDEDF2', off=(8, 8))
    ears(c, N_SKIN, 94)
    hd = head_base(c, N_SKIN, 94, 106, 0.9); filled(c, hd, N_SKIN, off=(12, 10), hl=True)
    for k in range(3): c.drawArc(skia.Rect.MakeLTRB(-40, -88 + k * 9, 40, -60 + k * 9), 200, 140, False, P(shade(N_SKIN, .7), 2.5))
    hair = blob([(-96, -10), (-100, -78), (-58, -120), (0, -128), (58, -120), (100, -78), (96, -10), (68, -78), (0, -94), (-68, -78)])
    filled(c, hair, '#EDEDF2', off=(8, 8), sh='#C9C9D4')
    c.drawCircle(0, -56, 7, P('#C8102E'))
    face(c, t, e, mouth=mouth[0], wide=mouth[1], look=look, blink=blink, skin=N_SKIN, glasses=True, brow_col='#BDBDC6', lash=True, seed=0.9)
    for sgn in (-1, 1): c.drawArc(skia.Rect.MakeLTRB(sgn * 62 - 14, 30, sgn * 62 + 14, 56), 0, 180, False, P(shade(N_SKIN, .7), 2.5))
    c.restore(); c.restore()

# ---------------------------------------------------------------- Chintu the cooker
def chintu(c, x, y, t, e, s=1.0, inflate=0.0, jiggle=0.0, helmet=0.0, mouth=(0, .5), look=(0, 0), steam=0.0, blink=False, glow=0.0):
    c.save(); c.translate(x, y)
    sq = 1 + 0.07 * math.sin(t * 32) * jiggle
    c.scale(s * (1 + 0.22 * inflate) / sq, s * (1 + 0.3 * inflate) * sq)
    c.drawOval(skia.Rect.MakeLTRB(-170, -10, 170, 22), P('#000000', a=60, blur=10))
    if glow > 0:
        c.drawOval(skia.Rect.MakeLTRB(-200, -320, 200, 40), P('#FF3B30', a=90 * glow, blur=40))
    body = blob([(-150, -230), (150, -230), (158, -120), (148, -10), (110, 6), (-110, 6), (-148, -10), (-158, -120)])
    g = skia.GradientShader.MakeLinear([skia.Point(-150, 0), skia.Point(150, 0)],
                                       [C('#8E97A3'), C('#E9EDF1'), C('#FFFFFF'), C('#C3CAD3'), C('#7D8691')], [0, .3, .42, .7, 1])
    c.drawPath(body, skia.Paint(AntiAlias=True, Shader=g))
    if inflate > 0.3: c.drawPath(body, P('#FF4A3A', a=110 * (inflate - 0.3)))
    c.drawPath(body, P(INK, 5.5))
    c.drawLine(-120, -36, 120, -36, P('#8A929D', 4))
    c.drawRect(skia.Rect.MakeXYWH(-60, -220, 22, 200), P('#FFFFFF', a=90))
    # handle
    c.save(); c.rotate(-3 + 4 * math.sin(t * 28) * jiggle)
    filled(c, rrect(0, -268, 340, 40, 20), '#2A2C31', lw=5, off=(0, 8))
    filled(c, rrect(-30, -266, 60, 30, 12), '#2A2C31', lw=4)
    c.restore()
    lid = oval(0, -236, 160, 30); filled(c, lid, '#D9DEE4', lw=5, off=(0, 8))
    wob = 14 * math.sin(t * 44) * jiggle
    c.save(); c.translate(0, -262); c.rotate(wob)
    filled(c, rrect(-16, -54, 32, 54, 10), '#3F434C', lw=4.5, off=(5, 0)); filled(c, oval(0, -62, 15, 13), '#3F434C', lw=4)
    c.restore()
    c.save(); c.translate(0, -130); face(c, t, e, mouth=mouth[0], wide=mouth[1], look=look, blink=blink, skin='#C9CFD6', nose=False, scale=0.95, eye_dx=46, mouth_y=52, seed=0.3); c.restore()
    if helmet > 0.01:
        c.save(); c.translate(0, -300 - 260 * (1 - ease_back(helmet)))
        hp = skia.Path(); hp.addArc(skia.Rect.MakeLTRB(-130, -120, 130, 120), 180, 180); hp.close()
        filled(c, hp, '#FFC928', lw=5.5, off=(10, 8), hl=True)
        filled(c, rrect(-160, -12, 320, 28, 14), '#F0A800', lw=5)
        filled(c, rrect(-22, -120, 44, 108, 14), '#FFE27A', lw=4)
        c.restore()
    c.restore()
    if steam > 0:
        for i in range(7):
            ph = (t * 1.3 + i / 7) % 1
            sx = x + (math.sin(i * 2.3 + t * 2.4) * 34 + (ph * 40 if i % 2 else -ph * 40)) * s
            sy = y - (340 + ph * 300) * s * (1 + 0.3 * inflate)
            c.drawCircle(sx, sy, (22 + ph * 46) * s, P('#FFFFFF', a=190 * (1 - ph) * steam, blur=6))

import skia, math, random
import numpy as np

W, H = 1920, 1080
FPS = 30

# ---------- colors, paints, fonts ----------
YEL = '#FFD21F'
GRAY = '#8E97A6'
GRAY_D = '#626a79'
GRAY_L = '#B9C1CD'
SUIT = '#EEF1F6'
SUIT_D = '#B9C0CC'
NAVY = '#0B1124'


def col(h, a=1.0):
    h = h.lstrip('#')
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * max(0.0, min(1.0, a))))


def mix(h1, h2, t):
    a = [int(h1.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(h2.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    t = max(0.0, min(1.0, t))
    return '#%02x%02x%02x' % tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def P(color='#ffffff', a=1.0, stroke=None, cap='round', blur=None, shader=None):
    p = skia.Paint(AntiAlias=True)
    p.setColor(col(color, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None:
        p.setShader(shader)
    return p


def lin(x0, y0, x1, y1, colors, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)],
                                         [col(*c) if isinstance(c, tuple) else col(c) for c in colors], pos)


def rad(x, y, r, colors, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(x, y), r,
                                         [col(*c) if isinstance(c, tuple) else col(c) for c in colors], pos)


import os as _os
_FONT_DIRS = [_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fonts'),
              '/usr/share/fonts/truetype/google-fonts/ofl/anton', '/usr/share/fonts/truetype/google-fonts/ofl/firasans',
              '/usr/share/fonts/truetype/dejavu']


def _tf(family, style, filename):
    """System font if installed, else the file from fonts/ (setup.sh downloads it)."""
    tf = skia.Typeface(family, style) if style is not None else skia.Typeface(family)
    if tf is not None and tf.getFamilyName() == family:
        return tf
    for d in _FONT_DIRS:
        p = _os.path.join(d, filename)
        if _os.path.exists(p):
            return skia.Typeface.MakeFromFile(p)
    raise RuntimeError('Font missing: %s (%s). Run setup.sh.' % (family, filename))


TF = {
    'anton': _tf('Anton', None, 'Anton-Regular.ttf'),
    'black': _tf('Fira Sans', skia.FontStyle(900, 5, skia.FontStyle.kUpright_Slant), 'FiraSans-Black.ttf'),
    'xbold': _tf('Fira Sans', skia.FontStyle(800, 5, skia.FontStyle.kUpright_Slant), 'FiraSans-ExtraBold.ttf'),
    'bold': _tf('Fira Sans', skia.FontStyle.Bold(), 'FiraSans-Bold.ttf'),
    'reg': _tf('Fira Sans', None, 'FiraSans-Regular.ttf'),
    'sym': _tf('DejaVu Sans', skia.FontStyle.Bold(), 'DejaVuSans-Bold.ttf'),
}
_fonts = {}
# caption words shown in yellow besides numbers; render.py fills this from script.json "highlight"
HIGHLIGHT = set()


def font(name, size):
    key = (name, round(size, 1))
    if key not in _fonts:
        f = skia.Font(TF[name], size)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        f.setSubpixel(True)
        _fonts[key] = f
    return _fonts[key]


def _segs(s, f):
    if '✓' not in s:
        return [(s, f)]
    out = []
    for i, part in enumerate(s.split('✓')):
        if i:
            out.append(('✓', 'sym'))
        if part:
            out.append((part, f))
    return out


def tw(s, size, f='black'):
    return sum(font(ff, size).measureText(ss_) for ss_, ff in _segs(s, f))


def text(c, s, x, y, size, f='black', color='#ffffff', a=1.0, align='center', stroke=0, stroke_col='#000000',
         shadow=0.0):
    w = tw(s, size, f)
    if align == 'center':
        x -= w / 2
    elif align == 'right':
        x -= w
    for seg, ff in _segs(s, f):
        fn = font(ff, size * (0.85 if ff == 'sym' else 1.0))
        if shadow:
            c.drawString(seg, x + size * 0.03, y + size * 0.06, fn, P('#000000', shadow * a, blur=size * 0.06))
        if stroke:
            c.drawString(seg, x, y, fn, P(stroke_col, a, stroke=stroke))
        c.drawString(seg, x, y, fn, P(color, a))
        x += font(ff, size).measureText(seg)
    return w


def wrap(s, size, maxw, f='bold'):
    words = s.split()
    lines, cur = [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if tw(t, size, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


# ---------- math / easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ss(e0, e1, x):
    if e1 == e0:
        return 1.0 if x >= e1 else 0.0
    t = clamp((x - e0) / (e1 - e0))
    return t * t * (3 - 2 * t)


def eout(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ein(t):
    t = clamp(t)
    return t ** 3


def eio(t):
    t = clamp(t)
    return 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2


def back(t):
    t = clamp(t)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def noise1(x, seed=0):
    # smooth value noise in [-1,1]
    i = math.floor(x)
    f = x - i

    def h(n):
        n = (n * 374761393 + seed * 668265263) & 0xffffffff
        n = (n ^ (n >> 13)) * 1274126177 & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1.0

    u = f * f * (3 - 2 * f)
    return h(i) * (1 - u) + h(i + 1) * u


# ---------- layers ----------
def layer(w, h, fn):
    s = skia.Surface(int(w), int(h))
    cc = s.getCanvas()
    cc.clear(skia.ColorTRANSPARENT)
    fn(cc)
    return s.makeImageSnapshot()


SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kNone)


def draw_img(c, img, x, y, scale=1.0, alpha=1.0):
    c.save()
    c.translate(x, y)
    c.scale(scale, scale)
    p = skia.Paint(AntiAlias=True)
    p.setAlphaf(clamp(alpha))
    c.drawImage(img, 0, 0, SAMP, p)
    c.restore()


def fill(c, color, a=1.0):
    c.drawRect(skia.Rect(0, 0, W, H), P(color, a))


def vgrad(c, stops, pos=None, x0=0, y0=0, x1=W, y1=H):
    c.drawRect(skia.Rect(x0, y0, x1, y1), P(shader=lin(0, y0, 0, y1, stops, pos)))


def vignette(c, a=0.55):
    c.drawRect(skia.Rect(0, 0, W, H), P(shader=rad(W / 2, H / 2, W * 0.75, [('#000000', 0), ('#000000', 0), ('#000000', a)], [0, 0.55, 1])))


_star_cache = {}


def starfield(w=W, h=H, n=420, seed=1, tint='#ffffff'):
    key = (w, h, n, seed, tint)
    if key in _star_cache:
        return _star_cache[key]
    rnd = random.Random(seed)

    def f(cc):
        for _ in range(n):
            x, y = rnd.random() * w, rnd.random() * h
            r = rnd.choice([0.7, 0.8, 0.9, 1.0, 1.2, 1.4, 1.7, 2.2])
            a = rnd.uniform(0.3, 1.0)
            cc.drawCircle(x, y, r, P(tint, a))
            if r > 1.6:
                cc.drawCircle(x, y, r * 3.2, P('#bcd4ff', 0.22, blur=3.5))

    img = layer(w, h, f)
    _star_cache[key] = img
    return img


def twinkles(c, t, n=24, seed=5, a=1.0, region=(0, 0, W, H)):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    for i in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        ph = rnd.random() * 6.28
        sp = rnd.uniform(1.0, 2.6)
        b = 0.5 + 0.5 * math.sin(t * sp + ph)
        r = rnd.uniform(1.4, 2.4)
        c.drawCircle(x, y, r, P('#ffffff', a * (0.35 + 0.65 * b)))
        c.drawCircle(x, y, r * 4, P('#cfe0ff', a * 0.25 * b, blur=4))


def glow_dot(c, x, y, r, color='#ffffff', a=1.0, flare=True):
    c.drawCircle(x, y, r * 6, P(color, 0.18 * a, blur=r * 3))
    c.drawCircle(x, y, r * 2.2, P(color, 0.45 * a, blur=r))
    c.drawCircle(x, y, r, P('#ffffff', a))
    if flare:
        c.drawLine(x - r * 7, y, x + r * 7, y, P(color, 0.35 * a, stroke=1.4))
        c.drawLine(x, y - r * 7, x, y + r * 7, P(color, 0.35 * a, stroke=1.4))


def particles(c, t, n, seed, region, color='#ffffff', a=0.5, rmin=1, rmax=3, vx=8, vy=-6, blur=None):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = region
    w_, h_ = x1 - x0, y1 - y0
    for i in range(n):
        x = x0 + ((rnd.random() * w_ + t * vx * rnd.uniform(0.5, 1.5)) % w_)
        y = y0 + ((rnd.random() * h_ + t * vy * rnd.uniform(0.5, 1.5)) % h_)
        r = rnd.uniform(rmin, rmax)
        c.drawCircle(x, y, r, P(color, a * rnd.uniform(0.4, 1.0), blur=blur))


def dashed_circle(c, x, y, r, color='#ffffff', a=1.0, width=3, rot=0.0, segs=24):
    for i in range(segs):
        a0 = rot + i * 360 / segs
        c.drawArc(skia.Rect(x - r, y - r, x + r, y + r), a0, 360 / segs * 0.55, False, P(color, a, stroke=width, cap='butt'))


def rrect(c, x0, y0, x1, y1, r, paint):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r), paint)


# ---------- planets ----------
_tex = {}


def earth_tex(D=900, seed=7):
    key = ('earth', D, seed)
    if key in _tex:
        return _tex[key]
    rnd = random.Random(seed)
    w, h = 2 * D, D
    k = D / 1000

    def f(cc):
        cc.drawRect(skia.Rect(0, 0, w, h), P('#1d5aa3'))
        for _ in range(40):
            x, y, r = rnd.random() * w, rnd.random() * h, rnd.uniform(60, 220) * k
            cc.drawCircle(x, y, r, P('#2c76c4', 0.35, blur=40 * k))
        blobs = []
        for _ in range(7):
            cx, cy = rnd.random() * D, rnd.uniform(0.22, 0.78) * h
            blobs.append([(cx + rnd.gauss(0, 85) * k, cy + rnd.gauss(0, 70) * k, rnd.uniform(35, 105) * k) for _ in range(16)])
        for pts in blobs:
            for off in (0, D):
                for (x, y, r) in pts:
                    cc.drawCircle(x + off, y, r, P('#3f8d4c'))
                for (x, y, r) in pts[:6]:
                    cc.drawCircle(x + off + r * 0.25, y + r * 0.1, r * 0.55, P('#9a8650', 0.75))
        cc.drawRect(skia.Rect(0, 0, w, h * 0.07), P('#eef5fb'))
        cc.drawRect(skia.Rect(0, h * 0.935, w, h), P('#eef5fb'))
        for _ in range(70):
            x, y = rnd.random() * D, rnd.random() * h
            rw, rh = rnd.uniform(50, 230) * k, rnd.uniform(10, 38) * k
            a = rnd.uniform(0.35, 0.8)
            for off in (0, D):
                cc.drawOval(skia.Rect(x + off - rw, y - rh, x + off + rw, y + rh), P('#ffffff', a, blur=7 * k))

    img = layer(w, h, f)
    _tex[key] = img
    return img


def draw_earth(c, cx, cy, r, t=0.0, spin=0.012, light=(-0.5, -0.45), night=0.88, glow=True, glow_a=1.0):
    tex = earth_tex()
    D = tex.height()
    if glow:
        c.drawCircle(cx, cy, r * 1.035, P('#7cc4ff', 0.6 * glow_a, blur=max(4, r * 0.05)))
    c.save()
    pth = skia.Path()
    pth.addCircle(cx, cy, r)
    c.clipPath(pth, doAntiAlias=True)
    off = (t * spin * D) % D
    s = 2 * r / D
    c.save()
    c.translate(cx - r, cy - r)
    c.scale(s, s)
    c.drawImage(tex, -off, 0, SAMP)
    c.restore()
    lx, ly = light
    c.drawCircle(cx, cy, r, P(shader=rad(cx + lx * r * 0.8, cy + ly * r * 0.8, r * 2.1,
                                         [('#000000', 0), ('#000000', 0.12), ('#02040c', night)], [0, 0.42, 0.82])))
    rs = 1 - min(0.14, 70.0 / r)
    c.drawCircle(cx, cy, r, P(shader=rad(cx, cy, r, [('#9fd8ff', 0), ('#9fd8ff', 0), ('#9fd8ff', 0.45)], [0, rs, 1])))
    c.restore()


def moon_tex(D=900, seed=11, base=('#bdbdbd', '#8c8c8c'), crater='#6f6f6f'):
    key = ('moon', D, seed, base, crater)
    if key in _tex:
        return _tex[key]
    rnd = random.Random(seed)
    k = D / 1000

    def f(cc):
        cc.drawCircle(D / 2, D / 2, D / 2, P(base[0]))
        for _ in range(26):
            x, y, r = rnd.random() * D, rnd.random() * D, rnd.uniform(60, 200) * k
            cc.drawCircle(x, y, r, P(base[1], 0.45, blur=30 * k))
        for _ in range(140):
            x, y = rnd.random() * D, rnd.random() * D
            r = abs(rnd.gauss(0, 28)) * k + 4 * k
            cc.drawCircle(x, y, r, P(crater, 0.55))
            cc.drawCircle(x - r * 0.15, y - r * 0.15, r * 0.82, P(base[1], 0.6))
            cc.drawArc(skia.Rect(x - r, y - r, x + r, y + r), 20, 150, False, P('#ffffff', 0.18, stroke=max(1, r * 0.12)))

    img = layer(D, D, f)
    _tex[key] = img
    return img


def draw_moon(c, cx, cy, r, light=(-0.6, -0.3), night=0.9, tex=None):
    tex = tex or moon_tex()
    D = tex.height()
    c.save()
    pth = skia.Path()
    pth.addCircle(cx, cy, r)
    c.clipPath(pth, doAntiAlias=True)
    c.save()
    c.translate(cx - r, cy - r)
    c.scale(2 * r / D, 2 * r / D)
    c.drawImage(tex, 0, 0, SAMP)
    c.restore()
    lx, ly = light
    c.drawCircle(cx, cy, r, P(shader=rad(cx + lx * r * 0.8, cy + ly * r * 0.8, r * 2.1,
                                         [('#000000', 0), ('#000000', 0.15), ('#000000', night)], [0, 0.45, 0.85])))
    c.restore()


def mars_tex():
    return moon_tex(seed=23, base=('#c1603f', '#8f3b26'), crater='#6e2c1c')


# ---------- the character: "you" ----------
DEFAULT_POSE = dict(larm=10, larm2=4, rarm=-8, rarm2=-2, lleg=-5, lleg2=-3, rleg=5, rleg2=3)


def _limb(c, x0, y0, a1, l1, a2, l2, w, color, band=False, glove=None):
    x1 = x0 + math.sin(math.radians(a1)) * l1
    y1 = y0 + math.cos(math.radians(a1)) * l1
    x2 = x1 + math.sin(math.radians(a2)) * l2
    y2 = y1 + math.cos(math.radians(a2)) * l2
    p = skia.Path()
    p.moveTo(x0, y0)
    p.lineTo(x1, y1)
    p.lineTo(x2, y2)
    c.drawPath(p, P(color, stroke=w))
    if glove:
        c.drawCircle(x2, y2, w * 0.62, P(glove))
    if band:
        bx0, by0 = x1 + (x2 - x1) * 0.60, y1 + (y2 - y1) * 0.60
        bx1, by1 = x1 + (x2 - x1) * 0.80, y1 + (y2 - y1) * 0.80
        c.drawLine(bx0, by0, bx1, by1, P(YEL, stroke=w * 1.12, cap='butt'))
    return x2, y2


def pose_walk(t, freq=1.6, amp=1.0):
    s = math.sin(t * freq * 2 * math.pi)
    return dict(larm=-22 * s * amp, larm2=-10 * s * amp - 8, rarm=22 * s * amp, rarm2=10 * s * amp - 8,
                lleg=26 * s * amp, lleg2=26 * s * amp - 14 * max(0, s) * amp,
                rleg=-26 * s * amp, rleg2=-26 * s * amp - 14 * max(0, -s) * amp)


def pose_run(t, freq=2.4):
    s = math.sin(t * freq * 2 * math.pi)
    return dict(larm=-45 * s + 10, larm2=-45 * s + 80, rarm=45 * s + 10, rarm2=45 * s + 80,
                lleg=38 * s, lleg2=38 * s - 30 * max(0, s) - 10, rleg=-38 * s, rleg2=-38 * s - 30 * max(0, -s) - 10)


POSE_FLOAT = dict(larm=-55, larm2=-80, rarm=60, rarm2=95, lleg=-12, lleg2=-28, rleg=14, rleg2=-6)
POSE_SIT = dict(larm=20, larm2=70, rarm=25, rarm2=75, lleg=82, lleg2=0, rleg=86, rleg2=4)
POSE_REACH = dict(larm=15, larm2=10, rarm=150, rarm2=165, lleg=-5, lleg2=-3, rleg=5, rleg2=3)


def person(c, x, y, h=300, pose=None, suit=False, helmet=False, kid=False, back=False, alpha=1.0, body=None,
           band=True, flip=False, rot=0.0, backpack=None, shadow=False):
    pz = dict(DEFAULT_POSE)
    if pose:
        pz.update(pose)
    n = c.save()
    if alpha < 1:
        c.saveLayerAlpha(None, int(clamp(alpha) * 255))
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    if flip:
        c.scale(-1, 1)
    c.scale(h / 300.0, h / 300.0)
    bc = body or (SUIT if suit else GRAY)
    dark = SUIT_D if suit else GRAY_D
    hr = 40 if kid else 34
    hipy, neck, sh_y = -126, -226, -212
    tw_ = 80 if suit else 64
    lw = 32 if suit else 25
    if kid:
        hipy, neck, sh_y = -110, -196, -184
        tw_ = 58
        lw = 22
    leg_l = (hipy * -1) / 2
    if shadow:
        c.drawOval(skia.Rect(-70, -10, 70, 10), P('#000000', 0.35, blur=6))
    glove = SUIT_D if suit else None
    _limb(c, -tw_ * 0.18, hipy, pz['lleg'], leg_l + 2, pz['lleg2'], leg_l, lw, dark)
    _limb(c, -tw_ * 0.36, sh_y, pz['larm'], 50 if not kid else 42, pz['larm2'], 48 if not kid else 40, lw * 0.88, dark, glove=glove)
    if suit and backpack is not False:
        rrect(c, -tw_ / 2 - 26, neck + 6, -tw_ / 2 + 14, hipy + 8, 12, P(SUIT_D))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-tw_ / 2, neck, tw_ / 2, hipy + 14), 26, 26),
                P(shader=lin(-tw_ / 2, 0, tw_ / 2, 0, [bc, dark] if not back else [dark, bc])))
    if suit:
        c.drawRect(skia.Rect(-tw_ / 2 + 10, neck + 30, tw_ / 2 - 10, neck + 46), P('#d8dde6'))
        rrect(c, tw_ * 0.05, neck + 34, tw_ * 0.32, neck + 44, 2, P('#2b6fd6'))
    _limb(c, tw_ * 0.18, hipy, pz['rleg'], leg_l + 2, pz['rleg2'], leg_l, lw, bc)
    hy = neck - hr + 6
    if helmet:
        hr2 = hr * 1.42
        c.drawCircle(0, hy, hr2, P(shader=rad(-hr2 * 0.35, hy - hr2 * 0.4, hr2 * 1.5, ['#ffffff', SUIT, SUIT_D], [0, 0.55, 1])))
        if not back:
            vis = skia.Path()
            vis.addOval(skia.Rect(-hr2 * 0.35, hy - hr2 * 0.62, hr2 * 0.95, hy + hr2 * 0.55))
            c.save()
            cp = skia.Path()
            cp.addCircle(0, hy, hr2 * 0.9)
            c.clipPath(cp, doAntiAlias=True)
            c.drawPath(vis, P(shader=lin(0, hy - hr2, hr2, hy + hr2, ['#ffe7a1', '#d9962f', '#6b3f10'], [0, 0.45, 1])))
            c.drawOval(skia.Rect(hr2 * 0.05, hy - hr2 * 0.5, hr2 * 0.35, hy - hr2 * 0.05), P('#ffffff', 0.55))
            c.restore()
        c.drawCircle(0, hy, hr2, P('#9aa3b2', stroke=4))
    else:
        c.drawCircle(0, hy, hr, P(shader=rad(-hr * 0.35 if not back else hr * 0.2, hy - hr * 0.45, hr * 1.65,
                                              ['#d2d8e1', bc if not suit else GRAY, GRAY_D], [0, 0.5, 1])))
    _limb(c, tw_ * 0.36, sh_y, pz['rarm'], 50 if not kid else 42, pz['rarm2'], 48 if not kid else 40, lw * 0.88, bc,
          band=band, glove=glove)
    c.restoreToCount(n)


# ---------- props ----------
def telescope(c, x, y, s=1.0, ang=-38):
    c.save()
    c.translate(x, y)
    c.scale(s, s)
    for dx in (-40, 0, 40):
        c.drawLine(0, -110, dx, 0, P('#3b4255', stroke=6))
    c.save()
    c.translate(0, -115)
    c.rotate(ang)
    rrect(c, -95, -16, 95, 16, 8, P(shader=lin(0, -16, 0, 16, ['#e9edf3', '#a9b1bf'])))
    rrect(c, 70, -21, 104, 21, 6, P('#2c3346'))
    rrect(c, -110, -8, -90, 8, 3, P('#2c3346'))
    c.restore()
    c.restore()


def rocket_f9(c, x, y, h, flame=0.0, t=0.0):
    """white two-stage rocket + capsule; (x,y)=base center."""
    w = h * 0.07
    c.save()
    c.translate(x, y)
    body_top = -h * 0.86
    c.drawRect(skia.Rect(-w / 2, body_top, w / 2, 0), P(shader=lin(-w / 2, 0, w / 2, 0, ['#ffffff', '#e8ebf0', '#a8afbb'], [0, 0.45, 1])))
    c.drawRect(skia.Rect(-w / 2, -h * 0.58, w / 2, -h * 0.53), P('#1c2130'))
    c.drawRect(skia.Rect(-w / 2, -h * 0.04, w / 2, 0), P('#1c2130'))
    for sx in (-1, 1):
        p = skia.Path()
        p.moveTo(sx * w / 2, -h * 0.07)
        p.lineTo(sx * w * 0.95, 0)
        p.lineTo(sx * w / 2, 0)
        p.close()
        c.drawPath(p, P('#1c2130'))
    cap = skia.Path()
    cap.moveTo(-w * 0.6, body_top)
    cap.lineTo(-w * 0.38, body_top - h * 0.08)
    cap.quadTo(0, body_top - h * 0.12, w * 0.38, body_top - h * 0.08)
    cap.lineTo(w * 0.6, body_top)
    cap.close()
    c.drawPath(cap, P(shader=lin(-w, 0, w, 0, ['#ffffff', '#cfd5de'])))
    c.drawRect(skia.Rect(-w * 0.6, body_top - h * 0.012, w * 0.6, body_top + h * 0.006), P('#1c2130'))
    c.drawCircle(-w * 0.12, body_top - h * 0.06, w * 0.08, P('#1c2130'))
    c.restore()
    if flame > 0:
        draw_flame(c, x, y, w * 1.1, h * 0.35 * flame, t)


def rocket_sls(c, x, y, h, flame=0.0, t=0.0):
    w = h * 0.085
    bw = h * 0.042
    c.save()
    c.translate(x, y)
    for sx in (-1, 1):
        bx = sx * (w / 2 + bw / 2)
        c.drawRect(skia.Rect(bx - bw / 2, -h * 0.62, bx + bw / 2, 0), P(shader=lin(bx - bw / 2, 0, bx + bw / 2, 0, ['#ffffff', '#c7cdd6'])))
        p = skia.Path()
        p.moveTo(bx - bw / 2, -h * 0.62)
        p.lineTo(bx, -h * 0.69)
        p.lineTo(bx + bw / 2, -h * 0.62)
        p.close()
        c.drawPath(p, P('#e9edf2'))
        c.drawRect(skia.Rect(bx - bw / 2, -h * 0.05, bx + bw / 2, 0), P('#2a2f3a'))
    c.drawRect(skia.Rect(-w / 2, -h * 0.74, w / 2, 0), P(shader=lin(-w / 2, 0, w / 2, 0, ['#ff9a3c', '#e8741c', '#a9480b'], [0, 0.5, 1])))
    c.drawRect(skia.Rect(-w * 0.42, -h * 0.84, w * 0.42, -h * 0.74), P(shader=lin(-w / 2, 0, w / 2, 0, ['#ffffff', '#bfc6d0'])))
    p = skia.Path()
    p.moveTo(-w * 0.42, -h * 0.84)
    p.lineTo(-w * 0.2, -h * 0.9)
    p.lineTo(w * 0.2, -h * 0.9)
    p.lineTo(w * 0.42, -h * 0.84)
    p.close()
    c.drawPath(p, P('#dfe4ea'))
    c.drawLine(0, -h * 0.9, 0, -h * 0.985, P('#dfe4ea', stroke=w * 0.08))
    c.restore()
    if flame > 0:
        draw_flame(c, x - w / 2 - bw / 2, y, bw * 1.3, h * 0.32 * flame, t, seed=3)
        draw_flame(c, x + w / 2 + bw / 2, y, bw * 1.3, h * 0.32 * flame, t, seed=4)
        draw_flame(c, x, y, w * 0.9, h * 0.26 * flame, t, seed=5)


def draw_flame(c, x, y, w, L, t, seed=1):
    fl = 1 + 0.12 * noise1(t * 14, seed) + 0.06 * math.sin(t * 60 + seed)
    L = L * fl
    c.drawOval(skia.Rect(x - w * 2.2, y - w * 0.6, x + w * 2.2, y + L * 0.9), P('#ff8a1f', 0.35, blur=w * 0.9))
    for (ww, ll, colr, a) in ((1.0, 1.0, '#ff7b1c', 0.95), (0.72, 0.78, '#ffc04d', 0.95), (0.42, 0.52, '#fff4d6', 1.0)):
        p = skia.Path()
        p.moveTo(x - w * ww / 2, y)
        p.cubicTo(x - w * ww * 0.6, y + L * ll * 0.35, x - w * ww * 0.12, y + L * ll * 0.8, x, y + L * ll)
        p.cubicTo(x + w * ww * 0.12, y + L * ll * 0.8, x + w * ww * 0.6, y + L * ll * 0.35, x + w * ww / 2, y)
        p.close()
        c.drawPath(p, P(colr, a))


def smoke(c, x, y, t, t0, n=60, spread=1.0, seed=2, scale=1.0, col_='#d8d2c8', a=0.9):
    """billowing smoke clouds from (x,y) starting at t0."""
    if t < t0:
        return
    rnd = random.Random(seed)
    for i in range(n):
        birth = t0 + rnd.random() * 3.0
        age = t - birth
        if age < 0:
            continue
        ang = rnd.uniform(-1, 1) * math.pi * 0.5 * spread
        sp = rnd.uniform(120, 420) * scale
        px = x + math.sin(ang) * sp * (1 - math.exp(-age * 1.2)) * 1.6
        py = y + 10 * scale - abs(math.cos(ang)) * 30 * scale * age + rnd.uniform(-20, 20) * scale
        r = (40 + age * rnd.uniform(40, 90)) * scale
        shade = mix(col_, '#8f8780', rnd.random() * 0.6)
        c.drawCircle(px, py, r, P(shade, a * clamp(1.2 - age * 0.12)))


def capsule(c, x, y, s=1.0, rot=0.0, heat=False):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    p = skia.Path()
    p.moveTo(-60, 40)
    p.lineTo(-34, -40)
    p.quadTo(0, -52, 34, -40)
    p.lineTo(60, 40)
    p.close()
    c.drawPath(p, P(shader=lin(-60, 0, 60, 0, ['#ffffff', '#d5dbe3', '#9ea6b3'], [0, 0.5, 1])))
    rrect(c, -64, 34, 64, 50, 8, P('#2a2f3a' if not heat else '#5a2a12'))
    for wx in (-18, 14):
        c.drawCircle(wx, -6, 7, P('#1a2233'))
    c.restore()


def iss(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    c.drawRect(skia.Rect(-330, -9, 330, 9), P('#9aa3b1'))
    for k in range(-320, 330, 24):
        c.drawLine(k, -9, k + 12, 9, P('#6d7582', stroke=2))
    for sx in (-1, 1):
        for xx in (230, 300):
            for sy in (-1, 1):
                x0 = sx * xx - 26
                y0 = sy * 16 if sy > 0 else -16 - 150
                rrect(c, x0, y0, x0 + 52, y0 + 150, 2, P(shader=lin(x0, 0, x0 + 52, 0, ['#d9a441', '#9a6a1c'])))
                for gy in range(0, 150, 15):
                    c.drawLine(x0, y0 + gy, x0 + 52, y0 + gy, P('#5b3b0c', 0.6, stroke=1.2))
    rrect(c, -90, -26, 90, 26, 24, P(shader=lin(0, -26, 0, 26, ['#ffffff', '#c3c9d3'])))
    rrect(c, -22, -95, 22, 95, 20, P(shader=lin(-22, 0, 22, 0, ['#ffffff', '#c3c9d3'])))
    for xx in (-140, 140):
        rrect(c, xx - 40, 30, xx + 40, 110, 3, P('#f2f4f7', 0.95))
    c.restore()


def jet(c, x, y, s=1.0, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(s, s)
    body = skia.Path()
    body.moveTo(-230, 0)
    body.cubicTo(-150, -28, 60, -26, 230, -6)
    body.lineTo(230, 8)
    body.cubicTo(60, 24, -150, 22, -230, 0)
    body.close()
    wing = skia.Path()
    wing.moveTo(-10, 4)
    wing.lineTo(-90, 120)
    wing.lineTo(-40, 120)
    wing.lineTo(70, 8)
    wing.close()
    c.drawPath(wing, P('#c9ced6'))
    c.drawPath(body, P(shader=lin(0, -26, 0, 24, ['#ffffff', '#cfd5de'])))
    tail = skia.Path()
    tail.moveTo(150, -8)
    tail.lineTo(205, -88)
    tail.lineTo(232, -88)
    tail.lineTo(222, -6)
    tail.close()
    c.drawPath(tail, P('#e9edf2'))
    c.drawLine(-160, 4, 200, 2, P('#2b6fd6', stroke=6))
    can = skia.Path()
    can.moveTo(-120, -14)
    can.cubicTo(-90, -44, -20, -44, 10, -18)
    can.close()
    c.drawPath(can, P('#22324a'))
    c.restore()


def cloud(c, x, y, s, a=1.0, color='#ffffff'):
    for (dx, dy, r) in ((0, 0, 60), (55, -18, 70), (115, 0, 55), (60, 18, 60), (-45, 12, 42)):
        c.drawCircle(x + dx * s, y + dy * s, r * s, P(color, a))


def clock_text(c, s, x, y, size=80, a=1.0):
    rrect(c, x - tw(s, size, 'anton') / 2 - 26, y - size * 0.95, x + tw(s, size, 'anton') / 2 + 26, y + size * 0.25, 14, P('#000000', 0.55 * a))
    text(c, s, x, y, size, 'anton', '#ff5a4f', a)


# ---------- overlays ----------
def hud(c, level, name, a=1.0, t=0.0, label=None, total=10):
    if a <= 0:
        return
    x, y = 56, 58
    label = label or 'LEVEL %d' % level
    bx = x + max(178, tw(label, 44, 'anton') + 24)
    rrect(c, x - 22, y - 30, bx + total * 28 + 4, y + 64, 16, P('#05070f', 0.42 * a))
    text(c, label, x, y + 18, 44, 'anton', '#ffffff', a, align='left')
    for i in range(total):
        x0 = bx + i * 28
        if i < level - 1:
            rrect(c, x0, y - 2, x0 + 22, y + 12, 3, P(YEL, a))
        elif i == level - 1:
            pulse = 0.65 + 0.35 * math.sin(t * 5)
            rrect(c, x0, y - 2, x0 + 22, y + 12, 3, P(YEL, a * pulse))
            rrect(c, x0 - 3, y - 5, x0 + 25, y + 15, 4, P(YEL, a * 0.5 * pulse, stroke=2))
        else:
            rrect(c, x0, y - 2, x0 + 22, y + 12, 3, P('#ffffff', 0.22 * a))
    text(c, name.upper(), bx, y + 50, 24, 'bold', '#d7dce6', a, align='left')


def level_slam(c, t, level, name, label=None):
    """big level title over the first ~1.5 s of a level scene."""
    if t > 1.55:
        return
    inn = eout(t / 0.22)
    out = 1 - ss(1.1, 1.5, t)
    a = inn * out
    fill(c, '#02040a', 0.62 * out)
    sc = lerp(1.35, 1.0, eout(t / 0.25))
    c.save()
    c.translate(W / 2, H / 2 - 10)
    c.scale(sc, sc)
    bar_w = lerp(0, 760, eout((t - 0.05) / 0.4))
    c.drawRect(skia.Rect(-bar_w / 2, 58, bar_w / 2, 66), P(YEL, a))
    label = label or 'LEVEL %d' % level
    size = 210
    while tw(label, size, 'anton') > 1500 and size > 90:
        size -= 10
    text(c, label, 0, 30, size, 'anton', '#ffffff', a, shadow=0.5)
    text(c, name.upper(), 0, 140, 64, 'black', YEL, a, shadow=0.5)
    c.restore()


def fact_card(c, t_rel, dur, msg):
    """t_rel = time since card appeared."""
    if t_rel < 0 or t_rel > dur + 0.4:
        return
    a_in = back(t_rel / 0.45)
    a_out = 1 - ss(dur, dur + 0.35, t_rel)
    cw = 620
    lines = wrap(msg, 36, cw - 70, 'bold')
    ch = 62 + len(lines) * 46 + 18
    x1 = W - 56
    x0 = x1 - cw
    off = (1 - a_in) * (cw + 80) + (1 - a_out) * (cw + 80)
    y0 = 52
    c.save()
    c.translate(off, 0)
    rrect(c, x0 + 6, y0 + 10, x1 + 6, y0 + ch + 10, 18, P('#000000', 0.35, blur=12))
    rrect(c, x0, y0, x1, y0 + ch, 18, P('#0b1020', 0.86))
    rrect(c, x0, y0, x0 + 10, y0 + ch, 4, P(YEL))
    text(c, 'FACT', x0 + 36, y0 + 44, 24, 'black', YEL, align='left')
    for i, ln in enumerate(lines):
        text(c, ln, x0 + 36, y0 + 92 + i * 46, 36, 'bold', '#ffffff', align='left')
    c.restore()


def caption_chunks(line):
    words = line['cap'].split()
    chunks, cur = [], []
    for w_ in words:
        cur.append(w_)
        if len(cur) >= 6 or len(' '.join(cur)) >= 30 or w_.endswith(('.', '?', ':')) and len(cur) >= 2:
            chunks.append(cur)
            cur = []
    if cur:
        if chunks and len(cur) == 1 and len(' '.join(chunks[-1] + cur)) < 38:
            chunks[-1] += cur
        else:
            chunks.append(cur)
    total = sum(len(' '.join(ch)) + 2 for ch in chunks)
    out, acc = [], 0.0
    for ch in chunks:
        frac = (len(' '.join(ch)) + 2) / total
        out.append((line['start'] + acc * line['dur'], line['start'] + (acc + frac) * line['dur'], ch))
        acc += frac
    return out


def draw_caption(c, words, t_rel, y=H - 86, size=56):
    pop = lerp(0.9, 1.0, eout(t_rel / 0.1))
    a = clamp(t_rel / 0.06)
    space = tw(' ', size, 'black')
    widths = [tw(w_, size, 'black') for w_ in words]
    total = sum(widths) + space * (len(words) - 1)
    c.save()
    c.translate(W / 2, y)
    c.scale(pop, pop)
    x = -total / 2
    for w_, wd in zip(words, widths):
        hl = any(ch.isdigit() for ch in w_) or w_.strip('.,!?:') in HIGHLIGHT
        text(c, w_, x, 0, size, 'black', YEL if hl else '#ffffff', a, align='left', stroke=11, stroke_col='#05070d')
        x += wd + space
    c.restore()


def stamp(c, s, x, y, t_rel, size=90, color='#ff4d4d', rot=-8):
    if t_rel < 0:
        return
    sc = lerp(1.8, 1.0, eout(t_rel / 0.18))
    a = clamp(t_rel / 0.1)
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    c.scale(sc, sc)
    w = tw(s, size, 'anton')
    rrect(c, -w / 2 - 24, -size * 0.92, w / 2 + 24, size * 0.28, 10, P(color, a, stroke=7))
    text(c, s, 0, 0, size, 'anton', color, a)
    c.restore()

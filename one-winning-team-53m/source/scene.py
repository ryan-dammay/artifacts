import math, sys, os
import numpy as np
import skia

W, H = 3840, 2160
FPS = 30
DUR = 16.0
CX = W / 2

POPPINS = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
SERIF = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"  # headline (sans)

rng = np.random.default_rng(53)

# ---------------------------------------------------------------- helpers
def smooth(a, b, t):
    if t <= a: return 0.0
    if t >= b: return 1.0
    x = (t - a) / (b - a)
    return x * x * (3 - 2 * x)

def ease_out(a, b, t):
    if t <= a: return 0.0
    if t >= b: return 1.0
    x = (t - a) / (b - a)
    return 1 - (1 - x) ** 3

def ease_io(a, b, t):
    if t <= a: return 0.0
    if t >= b: return 1.0
    x = (t - a) / (b - a)
    return 0.5 - 0.5 * math.cos(math.pi * x)

def to_image(rgba_float, premul=True):
    a = np.clip(rgba_float, 0, 1)
    if premul:
        a = a.copy()
        a[..., :3] *= a[..., 3:4]
    arr = (a * 255 + 0.5).astype(np.uint8)
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType,
                                alphaType=skia.kPremul_AlphaType)

def blur_np(img, sigma):
    # separable gaussian via FFT-free box approximations (3 passes)
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(img, sigma)

# ---------------------------------------------------------------- geometry
# spotlight cone
CONE_TOP_Y = -120.0
CONE_BOT_Y = 1985.0
CONE_TOP_W = 120.0     # half-width at top
CONE_BOT_W = 1250.0    # half-width at floor
FLOOR_Y = 1985.0
FLOOR_RX = 1450.0
FLOOR_RY = 135.0

def cone_halfw(y):
    return CONE_TOP_W + (CONE_BOT_W - CONE_TOP_W) * (y - CONE_TOP_Y) / (CONE_BOT_Y - CONE_TOP_Y)

# numerals
S = 2500.0
tf = skia.Typeface.MakeFromFile(POPPINS)
font = skia.Font(tf, S)

def glyph_path(ch, x, baseline):
    g = font.textToGlyphs(ch)[0]
    p = font.getPath(g)
    p.offset(x, baseline)
    return p

# placement (left edge / top edge in px, converted to origin)
#   5: bleeds left & top    3: centre, sits low, bleeds bottom    M: bleeds right & top
P5 = glyph_path("5", -170.0, -50 + 0.731 * S)
P3 = glyph_path("3", 1215.0 - 0.048 * S, 560 + 0.746 * S)
PM = glyph_path("M", 2110.0 - 0.075 * S, -20 + 0.695 * S)
GLYPHS = [P5, P3, PM]

def contours(path):
    """split path into list of (PathMeasure-ready) contours with lengths"""
    return path

GLYPH_CONTOURS = [contours(p) for p in GLYPHS]

# ---------------------------------------------------------------- static layers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def build_static():
    from scipy.ndimage import gaussian_filter
    # background: warm black with paper texture
    noise = rng.standard_normal((H, W)).astype(np.float32)
    fine = gaussian_filter(noise, 0.8) * 0.010
    coarse = gaussian_filter(rng.standard_normal((H // 8, W // 8)).astype(np.float32), 3)
    coarse = np.kron(coarse, np.ones((8, 8), np.float32)) * 0.012
    tex = fine + coarse
    bg = np.zeros((H, W, 4), np.float32)
    base = np.array([0.040, 0.035, 0.030], np.float32)
    bg[..., :3] = base + tex[..., None] * np.array([1.0, 0.92, 0.8])
    bg[..., 3] = 1

    # cone light (normalised intensity map)
    hw = cone_halfw(yy)
    dx = np.abs(xx - CX) / hw
    lateral = np.exp(-(dx ** 2) * 2.2) * (1 - smooth_np(0.85, 1.25, dx))
    v = np.clip((yy - CONE_TOP_Y) / (CONE_BOT_Y - CONE_TOP_Y), 0, 1)
    vertical = 0.18 + 0.82 * np.exp(-v * 2.6)
    vertical *= 1 - 0.55 * smooth_np(0.85, 1.0, v)
    cone = lateral * vertical
    # faint concentric banding like the reference
    band = 1 + 0.06 * np.sin(np.sqrt((xx - CX) ** 2 + (yy - CONE_TOP_Y) ** 2) / 55.0)
    cone = cone * band
    # bright source at top
    rsrc = np.sqrt(((xx - CX) / 1.0) ** 2 + ((yy + 40) / 0.8) ** 2)
    source = np.exp(-(rsrc / 160.0) ** 2) * 1.6 + np.exp(-(rsrc / 520.0) ** 2) * 0.35
    cone_col = np.array([1.0, 0.74, 0.40], np.float32)
    src_col = np.array([1.0, 0.86, 0.62], np.float32)
    cone_img = np.zeros((H, W, 4), np.float32)
    rgb = cone[..., None] * cone_col * 0.46 + source[..., None] * src_col * 0.55
    rgb = 1 - np.exp(-rgb * 1.1)
    cone_img[..., :3] = rgb
    cone_img[..., 3] = 1  # additive: alpha unused by Plus? keep 1 with premul rgb
    # floor pool
    fe = ((xx - CX) / FLOOR_RX) ** 2 + ((yy - FLOOR_Y) / FLOOR_RY) ** 2
    pool = np.exp(-fe * 1.6) * (1 - smooth_np(0.8, 1.1, fe))
    floor = np.zeros((H, W, 4), np.float32)
    floor[..., :3] = pool[..., None] * np.array([0.30, 0.22, 0.12]) * 0.55
    floor[..., 3] = 1
    # glitter on the floor
    n = 9000
    r = np.sqrt(rng.random(n)) ** 1.3
    ang = rng.random(n) * 2 * np.pi
    gx = (CX + np.cos(ang) * r * FLOOR_RX * 0.92).astype(int)
    gy = (FLOOR_Y + np.sin(ang) * r * FLOOR_RY * 0.92).astype(int)
    gb = (rng.random(n) ** 3) * (1 - r) ** 0.6
    glit = np.zeros((H, W), np.float32)
    ok = (gx >= 0) & (gx < W) & (gy >= 0) & (gy < H)
    np.add.at(glit, (gy[ok], gx[ok]), gb[ok] * 2.4)
    # streaky flakes
    for _ in range(70):
        rr = math.sqrt(rng.random()) * 0.8
        a = rng.random() * 2 * math.pi
        x0 = CX + math.cos(a) * rr * FLOOR_RX
        y0 = FLOOR_Y + math.sin(a) * rr * FLOOR_RY
        L = rng.uniform(6, 26)
        th = rng.uniform(-0.9, 0.9)
        for k in range(int(L)):
            px = int(x0 + k * math.cos(th)); py = int(y0 + k * math.sin(th) * 0.3)
            if 0 <= px < W and 0 <= py < H:
                glit[py, px] += 0.35 * (1 - rr)
    glit = gaussian_filter(glit, 1.1) * 3.0 + gaussian_filter(glit, 5) * 2.5
    floor[..., :3] += np.clip(glit, 0, 1.5)[..., None] * np.array([1.0, 0.78, 0.42])

    # light mask for strokes (alpha only)
    lm = np.clip(0.42 + 0.85 * cone * 1.0 + pool * 0.25 + source * 0.2, 0, 1)
    light = np.zeros((H, W, 4), np.float32)
    light[..., 3] = lm

    # vignette
    rx = (xx - CX) / (W * 0.62); ry = (yy - H * 0.52) / (H * 0.62)
    rv = np.sqrt(rx ** 2 + ry ** 2)
    vig = np.zeros((H, W, 4), np.float32)
    vig[..., 3] = np.clip((rv - 0.55) * 1.1, 0, 0.75)

    return (to_image(bg, premul=False), to_image_add(cone_img), to_image_add(floor),
            to_image(light, premul=False), to_image(vig, premul=True))

def smooth_np(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def to_image_add(img):
    # image used with Plus blend: store rgb directly, alpha = max(rgb) so premul is valid
    rgb = np.clip(img[..., :3], 0, 1)
    a = rgb.max(axis=2, keepdims=True)
    arr = (np.concatenate([rgb, a], axis=2) * 255 + 0.5).astype(np.uint8)
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType,
                                alphaType=skia.kPremul_AlphaType)

def build_fills():
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    c.clear(skia.ColorTRANSPARENT)
    shades = [(30, 26, 22), (26, 23, 20), (33, 29, 24)]
    for p, (r, g, b) in zip(GLYPHS, shades):
        c.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.ColorSetARGB(215, r, g, b)))
    return surf.makeImageSnapshot()

# ---------------------------------------------------------------- particles
NP = 1100
P_u = np.clip(rng.normal(0, 0.42, NP), -1.0, 1.0)          # lateral position in cone
P_y0 = rng.random(NP)
P_v = rng.uniform(0.020, 0.075, NP)                          # fraction of fall per second
P_size = np.where(rng.random(NP) < 0.06, rng.uniform(5, 9, NP), rng.uniform(1.6, 4.2, NP))
P_ph = rng.random(NP) * 2 * np.pi
P_tw = rng.uniform(1.5, 5.0, NP)
P_sw = rng.uniform(4, 22, NP)
P_bright = rng.uniform(0.35, 1.0, NP)
P_star = (P_size > 5.5)

def make_sprite(r, sigma_mul=0.5):
    n = int(r * 6) + 3
    yy_, xx_ = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2
    d = np.sqrt((xx_ - c) ** 2 + (yy_ - c) ** 2)
    core = np.exp(-(d / (r * 0.55)) ** 2)
    halo = np.exp(-(d / (r * 1.8)) ** 2) * 0.35
    a = np.clip(core + halo, 0, 1)
    img = np.zeros((n, n, 4), np.float32)
    img[..., 0] = a * 1.0; img[..., 1] = a * 0.86; img[..., 2] = a * 0.58; img[..., 3] = a
    arr = (img * 255 + 0.5).astype(np.uint8)
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType,
                                alphaType=skia.kPremul_AlphaType)

def make_star(r):
    n = int(r * 2) * 2 + 1
    yy_, xx_ = np.mgrid[0:n, 0:n].astype(np.float32)
    c = (n - 1) / 2
    dx = np.abs(xx_ - c); dy = np.abs(yy_ - c)
    d = np.sqrt(dx ** 2 + dy ** 2)
    arm = np.exp(-(dy / 1.6) ** 2) * np.exp(-dx / (r * 0.35)) + np.exp(-(dx / 1.6) ** 2) * np.exp(-dy / (r * 0.35))
    a = np.clip(arm * 0.9 + np.exp(-(d / (r * 0.12)) ** 2), 0, 1)
    img = np.zeros((n, n, 4), np.float32)
    img[..., 0] = a; img[..., 1] = a * 0.9; img[..., 2] = a * 0.7; img[..., 3] = a
    arr = (img * 255 + 0.5).astype(np.uint8)
    return skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType,
                                alphaType=skia.kPremul_AlphaType)

SPRITE = make_sprite(16)       # drawn scaled
STAR = make_star(60)

# ---------------------------------------------------------------- colours
def gold_shader(x0, y0, x1, y1):
    cols = [skia.ColorSetARGB(255, 140, 104, 46), skia.ColorSetARGB(255, 236, 205, 132),
            skia.ColorSetARGB(255, 178, 136, 66), skia.ColorSetARGB(255, 248, 228, 168),
            skia.ColorSetARGB(255, 160, 120, 54), skia.ColorSetARGB(255, 226, 190, 112),
            skia.ColorSetARGB(255, 132, 98, 42)]
    pos = [0.0, 0.18, 0.34, 0.5, 0.66, 0.82, 1.0]
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], cols, pos,
                                          skia.TileMode.kMirror)

GOLD = gold_shader(0, 0, 1400, 1100)

# ---------------------------------------------------------------- headline
serif_tf = skia.Typeface.MakeFromFile(SERIF)
HEAD_SIZE = 52.0
head_font = skia.Font(serif_tf, HEAD_SIZE)
HEAD_LINES = ["ONE", "WINNING", "TEAM"]
HEAD_TRACK = 0.45 * HEAD_SIZE
HEAD_LEAD = HEAD_SIZE * 1.62
HEAD_CX = 1826.0
HEAD_TOP = 972.0

def layout_headline():
    letters = []  # (char, x, baseline, line index, index)
    # justify every line to the width of the longest (like the card)
    widths = []
    for line in HEAD_LINES:
        ws = [head_font.measureText(ch) for ch in line]
        widths.append(ws)
    nat = [sum(ws) + HEAD_TRACK * (len(ws) - 1) for ws in widths]
    full = max(nat)
    idx = 0
    for li, (line, ws) in enumerate(zip(HEAD_LINES, widths)):
        gap = (full - sum(ws)) / (len(ws) - 1)
        x = HEAD_CX - full / 2
        base = HEAD_TOP + HEAD_SIZE * 0.72 + li * HEAD_LEAD
        for ch, w in zip(line, ws):
            letters.append((ch, x, base, li, idx))
            x += w + gap
            idx += 1
    return letters, full

HEAD_LETTERS, HEAD_W = layout_headline()

# ---------------------------------------------------------------- timeline
OUT_CONTENT = (13.3, 14.7)   # numerals + headline fade out
OUT_LIGHT = (14.3, 15.6)     # then the spotlight goes off -> black, matches frame 0

def content_alpha(t):
    return 1.0 - smooth(*OUT_CONTENT, t)

def spot_intensity(t):
    return _spot_on(t) * (1.0 - smooth(*OUT_LIGHT, t))

def _spot_on(t):
    if t < 0.5: return 0.0
    # flicker on
    if t < 0.62: return 0.55 * smooth(0.5, 0.62, t)
    if t < 0.72: return 0.55 - 0.4 * smooth(0.62, 0.72, t)
    if t < 0.82: return 0.15 + 0.5 * smooth(0.72, 0.82, t)
    return 0.65 + 0.35 * ease_out(0.82, 1.9, t)

DRAW_T = [(1.9, 4.1), (2.5, 4.7), (3.1, 5.3)]   # outline draw-on per glyph
FILL_T = (4.4, 6.2)
SHINE_T = [(5.6, 7.4), (10.6, 12.4)]
HEAD_T0 = 6.0

# ---------------------------------------------------------------- frame
class Renderer:
    def __init__(self):
        print("building static layers...", file=sys.stderr)
        self.bg, self.cone, self.floor, self.light, self.vig = build_static()
        self.fills = build_fills()
        self.surf = skia.Surface(W, H)
        print("ready", file=sys.stderr)

    def strokes(self, c, t, glow=True):
        for gi, cms in enumerate(GLYPH_CONTOURS):
            a, b = DRAW_T[gi]
            p = ease_io(a, b, t)
            if p <= 0:
                continue
            path = skia.Path()
            tips = []
            pm = skia.PathMeasure(cms, False, 1.0)
            while True:
                L = pm.getLength()
                seg = skia.Path()
                pm.getSegment(0, L * p, seg, True)
                path.addPath(seg)
                if p < 1:
                    res = pm.getPosTan(L * p)
                    if res:
                        tips.append(res[0])
                if not pm.nextContour():
                    break
            if glow:
                gp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=14,
                                Color=skia.ColorSetARGB(70, 230, 180, 90),
                                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
                c.drawPath(path, gp)
            sp = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=6.5,
                            StrokeJoin=skia.Paint.kRound_Join)
            sp.setShader(GOLD)
            c.drawPath(path, sp)
            self._tips = getattr(self, "_tips", []) + tips

    def render(self, t):
        c = self.surf.getCanvas()
        c.clear(skia.ColorBLACK)
        I = spot_intensity(t)
        s = 1.0 + 0.04 * ease_io(0, OUT_LIGHT[1], t)
        C = content_alpha(t)
        c.save()
        c.translate(CX, H * 0.5)
        c.scale(s, s)
        c.translate(-CX, -H * 0.5)
        samp = skia.SamplingOptions(skia.FilterMode.kLinear)

        c.drawImage(self.bg, 0, 0)
        # numerals fill
        fa = smooth(*FILL_T, t) * C
        if fa > 0:
            c.drawImage(self.fills, 0, 0, samp, skia.Paint(Alphaf=fa))
        # beam
        if I > 0:
            c.drawImage(self.cone, 0, 0, samp, skia.Paint(Alphaf=I, BlendMode=skia.BlendMode.kPlus))
            fl = I * smooth(0.8, 3.0, t)
            c.drawImage(self.floor, 0, 0, samp, skia.Paint(Alphaf=fl, BlendMode=skia.BlendMode.kPlus))

        # outlines, lit by the beam
        self._tips = []
        if t >= DRAW_T[0][0] and C > 0:
            c.saveLayer(None, skia.Paint(Alphaf=C))
            self.strokes(c, t)
            c.drawImage(self.light, 0, 0, samp, skia.Paint(BlendMode=skia.BlendMode.kDstIn))
            c.restore()
            # foil shine sweep
            for a, b in SHINE_T:
                if a < t < b:
                    k = (t - a) / (b - a)
                    bx = -800 + k * (W + 1600)
                    band = skia.GradientShader.MakeLinear(
                        [skia.Point(bx - 420, 0), skia.Point(bx + 420, 260)],
                        [skia.ColorSetARGB(0, 255, 240, 200), skia.ColorSetARGB(255, 255, 246, 220),
                         skia.ColorSetARGB(0, 255, 240, 200)], [0.0, 0.5, 1.0])
                    c.saveLayer(None, skia.Paint(BlendMode=skia.BlendMode.kPlus))
                    self.strokes(c, t, glow=True)
                    c.drawPaint(skia.Paint(Shader=band, BlendMode=skia.BlendMode.kSrcIn))
                    c.restore()
            # glowing pen tips while drawing
            for (x, y) in [(pt.x(), pt.y()) for pt in self._tips]:
                r = 34
                c.drawImageRect(SPRITE, skia.Rect.MakeXYWH(x - r * 3, y - r * 3, r * 6, r * 6), samp,
                                skia.Paint(BlendMode=skia.BlendMode.kPlus, Alphaf=0.9))

        # headline
        self.headline(c, t, C)

        # particles
        if I > 0:
            self.particles(c, t, I)
        c.restore()
        c.drawImage(self.vig, 0, 0)
        return self.surf

    def headline(self, c, t, C=1.0):
        if t < HEAD_T0 or C <= 0:
            return
        n = len(HEAD_LETTERS)
        for ch, x, base, li, idx in HEAD_LETTERS:
            st = HEAD_T0 + idx * 0.07
            a = smooth(st, st + 0.9, t) * C
            if a <= 0:
                continue
            dy = (1 - ease_out(st, st + 1.1, t)) * 26
            p = skia.Paint(AntiAlias=True, Alphaf=a)
            p.setShader(gold_shader(HEAD_CX - HEAD_W / 2, HEAD_TOP, HEAD_CX + HEAD_W / 2, HEAD_TOP + 300))
            c.drawString(ch, x, base + dy, head_font, p)

    def particles(self, c, t, I):
        samp = skia.SamplingOptions(skia.FilterMode.kLinear)
        span = CONE_BOT_Y - 40
        f = (P_y0 + P_v * t) % 1.0
        y = 40 + f * span
        hw = cone_halfw(y)
        x = CX + P_u * hw * 0.78 + np.sin(t * 0.7 + P_ph) * P_sw
        tw = 0.55 + 0.45 * np.sin(t * P_tw + P_ph)
        depth = np.exp(-f * 2.2) * 0.85 + 0.15       # denser / brighter near the source
        edge = 1 - np.clip((f - 0.92) / 0.08, 0, 1)   # fade as they reach the floor
        start = np.clip((t - 0.6 - P_y0 * 0.6) / 0.8, 0, 1)
        al = np.clip(P_bright * tw * depth * edge * start * I, 0, 1)
        paint = skia.Paint(BlendMode=skia.BlendMode.kPlus)
        for i in range(NP):
            if al[i] < 0.02:
                continue
            r = P_size[i]
            paint.setAlphaf(float(al[i]))
            c.drawImageRect(SPRITE, skia.Rect.MakeXYWH(x[i] - r * 3, y[i] - r * 3, r * 6, r * 6), samp, paint)
            if P_star[i] and tw[i] > 0.75:
                rs = r * 7 * (tw[i] - 0.75) / 0.25
                paint.setAlphaf(float(al[i]) * 0.9)
                c.drawImageRect(STAR, skia.Rect.MakeXYWH(x[i] - rs, y[i] - rs, rs * 2, rs * 2), samp, paint)

#!/usr/bin/env python3
"""Astral Age pilot — procedural frame renderer.

Renders 8 vertical 1080x1920 stills, all original: 80s New Age space-magic
fantasy. No borrowed art, no real people, no stock. Every visual is drawn
from code (gradients, noise nebulae, polygons, glow passes).
"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W, H = 1080, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames")
os.makedirs(OUT, exist_ok=True)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(size, bold=True):
    return ImageFont.truetype(FONT_B if bold else FONT_R, size)

def vgrad(w, h, stops):
    """Vertical gradient through color stops (0..1 positions)."""
    img = Image.new("RGB", (1, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]; p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                f = (t - p0) / max(1e-6, p1 - p0)
                px[0, y] = tuple(int(c0[j] + (c1[j] - c0[j]) * f) for j in range(3))
                break
        else:
            px[0, y] = stops[-1][1]
    return img.resize((w, h))

def nebula(w, h, seed, hues, density=1.0):
    """Soft cloudy nebula: low-res random blobs, blurred, tinted."""
    rnd = random.Random(seed)
    small = Image.new("L", (w // 8, h // 8), 0)
    d = ImageDraw.Draw(small)
    for _ in range(int(90 * density)):
        x = rnd.randint(0, small.width); y = rnd.randint(0, small.height)
        r = rnd.randint(8, 42)
        v = rnd.randint(28, 110)
        d.ellipse([x - r, y - r, x + r, y + r], fill=v)
    small = small.filter(ImageFilter.GaussianBlur(6)).resize((w, h), Image.BICUBIC)
    base = Image.new("RGB", (w, h), (0, 0, 0))
    # tint by mapping brightness through two hues
    lut_r, lut_g, lut_b = [], [], []
    (r0, g0, b0), (r1, g1, b1) = hues
    for i in range(256):
        f = i / 255.0
        lut_r.append(int(r0 + (r1 - r0) * f)); lut_g.append(int(g0 + (g1 - g0) * f)); lut_b.append(int(b0 + (b1 - b0) * f))
    tinted = Image.merge("RGB", [small.point(lut_r), small.point(lut_g), small.point(lut_b)])
    return ImageChops.screen(base, tinted)

def glow_layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))

def apply_glow(img, layer, blur=18, strength=1.0):
    g = layer.filter(ImageFilter.GaussianBlur(blur))
    if strength != 1.0:
        g = Image.blend(Image.new("RGBA", g.size, (0, 0, 0, 0)), g, strength)
    img.paste(Image.alpha_composite(img.convert("RGBA"), g).convert("RGB"), (0, 0))
    return img

def stars(img, n, seed, ymax=None, bright=1.0):
    rnd = random.Random(seed)
    layer = glow_layer(W, H)
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        x = rnd.randint(0, W - 1); y = rnd.randint(0, (ymax or H) - 1)
        r = rnd.choice([1, 1, 1, 2, 2, 3])
        b = int(rnd.randint(140, 255) * bright)
        col = (b, b, min(255, b + 20), 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if r >= 3 and rnd.random() < 0.5:
            L = rnd.randint(10, 26)
            d.line([x - L, y, x + L, y], fill=(b, b, 255, 90), width=1)
            d.line([x, y - L, x, y + L], fill=(b, b, 255, 90), width=1)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    return img

def ringed_planet(img, cx, cy, r, base, ring_col):
    layer = glow_layer(W, H)
    d = ImageDraw.Draw(layer)
    # rings behind
    for k, (rr, a) in enumerate([(r * 1.9, 60), (r * 1.65, 90), (r * 1.4, 120)]):
        d.ellipse([cx - rr, cy - rr * 0.28, cx + rr, cy + rr * 0.28], outline=ring_col + (a,), width=7)
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"), (0, 0))
    d2 = ImageDraw.Draw(img)
    d2.ellipse([cx - r, cy - r, cx + r, cy + r], fill=base)
    # terminator shading
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(4, 4, 18, 110))
    ds.ellipse([cx - r * 0.75, cy - r, cx + r * 0.55, cy + r], fill=(0, 0, 0, 0))
    sh = sh.filter(ImageFilter.GaussianBlur(30))
    img.paste(Image.alpha_composite(img.convert("RGBA"), sh).convert("RGB"), (0, 0))
    # bands
    d3 = ImageDraw.Draw(img)
    for i, yy in enumerate(range(cy - r + 18, cy + r - 10, 26)):
        wdt = int(2 * math.sqrt(max(0, r * r - (yy - cy) ** 2)))
        d3.line([cx - wdt // 2, yy, cx + wdt // 2, yy], fill=(255, 214, 170, 60) if i % 2 == 0 else (170, 220, 255, 50), width=7)
    return img

def traveller(img, cx, base_y, s, rim=(255, 190, 120), cloak=(8, 6, 20)):
    """Hooded traveller silhouette, standing, staff in right hand."""
    layer = glow_layer(W, H)
    d = ImageDraw.Draw(layer)
    # rim light: same silhouette shifted slightly toward light
    def shape(dd, dx, dy, col):
        pts = [(cx - 52 * s + dx, base_y + dy), (cx - 34 * s + dx, base_y - 210 * s + dy),
               (cx - 30 * s + dx, base_y - 296 * s + dy), (cx + 30 * s + dx, base_y - 296 * s + dy),
               (cx + 34 * s + dx, base_y - 210 * s + dy), (cx + 52 * s + dx, base_y + dy)]
        dd.polygon(pts, fill=col)
        dd.ellipse([cx - 30 * s + dx, base_y - 348 * s + dy, cx + 30 * s + dx, base_y - 288 * s + dy], fill=col)
    shape(d, -3, -3, rim + (255,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(6))).convert("RGB"), (0, 0))
    d2 = ImageDraw.Draw(img)
    shape(d2, 0, 0, cloak)
    # hood opening (dark face void)
    d2.ellipse([cx - 16 * s, base_y - 340 * s, cx + 16 * s, base_y - 300 * s], fill=(2, 2, 8))
    # staff with glowing orb
    sx = cx + 62 * s
    d2.line([sx, base_y - 330 * s, sx, base_y + 4], fill=(30, 22, 40), width=max(3, int(7 * s)))
    gl = glow_layer(W, H)
    dg = ImageDraw.Draw(gl)
    dg.ellipse([sx - 26 * s, base_y - 366 * s, sx + 26 * s, base_y - 314 * s], fill=(255, 220, 140, 255))
    dg.ellipse([sx - 12 * s, base_y - 352 * s, sx + 12 * s, base_y - 328 * s], fill=(255, 250, 220, 255))
    img = apply_glow(img, gl, blur=22)
    d3 = ImageDraw.Draw(img)
    d3.ellipse([sx - 13 * s, base_y - 353 * s, sx + 13 * s, base_y - 327 * s], fill=(255, 244, 200))
    return img

def spaced_text(img, y, text, size, fill, tracking=None, bold=True):
    d = ImageDraw.Draw(img)
    f = font(size, bold)
    sp = tracking if tracking is not None else int(size * 0.28)
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + sp * (len(text) - 1)
    x = (W - total) // 2
    for ch, wd in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += wd + sp

def bug(img, text="ASTRAL AGE"):
    d = ImageDraw.Draw(img)
    f = font(34, True)
    d.text((44, 40), "✦ " + text, font=f, fill=(255, 235, 190, 235))

def save(img, name):
    img.save(os.path.join(OUT, name), quality=95)
    print("wrote", name)

# ---------------- scenes ----------------

def scene1():
    img = vgrad(W, H, [(0.0, (10, 6, 34)), (0.45, (38, 16, 74)), (0.75, (96, 30, 88)), (1.0, (16, 8, 30))])
    img = ImageChops.screen(img, nebula(W, H, 11, ((150, 60, 140), (40, 180, 220)), 1.2))
    img = stars(img, 420, 21)
    img = ringed_planet(img, 830, 640, 120, (232, 190, 140), (255, 210, 160))
    # ridge
    d = ImageDraw.Draw(img)
    ridge = [(0, 1920), (0, 1560), (180, 1500), (420, 1580), (640, 1490), (860, 1570), (1080, 1510), (1080, 1920)]
    d.polygon(ridge, fill=(6, 4, 16))
    img = traveller(img, 540, 1560, 1.15)
    spaced_text(img, 210, "ASTRAL AGE", 92, (255, 240, 200))
    spaced_text(img, 330, "A NEW AGE SPACE MAGIC FANTASY", 30, (200, 225, 255), tracking=5)
    d2 = ImageDraw.Draw(img)
    d2.line([380, 400, 700, 400], fill=(255, 210, 140, 200), width=3)
    save(img, "scene1.png")

def chrome_pyramid(img, cx, cy, s):
    gl = glow_layer(W, H)
    dg = ImageDraw.Draw(gl)
    dg.polygon([(cx, cy - 320 * s), (cx - 260 * s, cy + 180 * s), (cx + 260 * s, cy + 180 * s)],
               outline=(140, 240, 255, 255), width=6)
    dg.line([cx, cy - 320 * s, cx, cy + 180 * s], fill=(255, 220, 160, 255), width=4)
    img = apply_glow(img, gl, blur=14)
    d = ImageDraw.Draw(img)
    d.polygon([(cx, cy - 320 * s), (cx, cy + 180 * s), (cx - 260 * s, cy + 180 * s)], fill=(196, 214, 232))
    d.polygon([(cx, cy - 320 * s), (cx, cy + 180 * s), (cx + 260 * s, cy + 180 * s)], fill=(88, 104, 138))
    d.polygon([(cx - 260 * s, cy + 180 * s), (cx + 260 * s, cy + 180 * s), (cx, cy + 260 * s)], fill=(52, 60, 88))
    d.line([cx, cy - 320 * s, cx, cy + 180 * s], fill=(255, 255, 255), width=4)
    # reflection pool
    d.ellipse([cx - 300 * s, cy + 250 * s, cx + 300 * s, cy + 330 * s], outline=(120, 200, 255, 140), width=3)
    return img

def scene2():
    img = vgrad(W, H, [(0.0, (4, 4, 18)), (0.6, (12, 10, 44)), (1.0, (30, 12, 52))])
    img = ImageChops.screen(img, nebula(W, H, 22, ((200, 70, 150), (30, 120, 200)), 0.9))
    img = stars(img, 520, 32)
    img = chrome_pyramid(img, 540, 760, 1.0)
    # floating chrome rings
    d = ImageDraw.Draw(img)
    for (rx, ry, rr, a) in [(220, 420, 90, 90), (880, 520, 120, 70), (820, 1250, 70, 110)]:
        d.ellipse([rx - rr, ry - rr * 0.32, rx + rr, ry + rr * 0.32], outline=(200, 230, 255, a), width=5)
    d.polygon([(0, 1920), (0, 1700), (1080, 1700), (1080, 1920)], fill=(5, 4, 14))
    img = traveller(img, 300, 1700, 0.8)
    bug(img)
    spaced_text(img, 1640, "THE SKY IS A MACHINE OF LIGHT", 34, (190, 220, 255), tracking=6)
    save(img, "scene2.png")

def sigil(img, cx, cy, r, col=(120, 240, 255)):
    gl = glow_layer(W, H)
    d = ImageDraw.Draw(gl)
    rnd = random.Random(7)
    for rr, wd, a in [(r, 6, 255), (r * 0.82, 3, 220), (r * 0.6, 4, 255), (r * 0.34, 3, 200)]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col + (a,), width=wd)
    for k in range(24):
        a = 2 * math.pi * k / 24
        x0, y0 = cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86
        x1, y1 = cx + math.cos(a) * r * 0.98, cy + math.sin(a) * r * 0.98
        d.line([x0, y0, x1, y1], fill=col + (220,), width=4)
    # rune ticks inside
    for k in range(12):
        a = 2 * math.pi * k / 12 + 0.26
        x0, y0 = cx + math.cos(a) * r * 0.4, cy + math.sin(a) * r * 0.4
        x1, y1 = cx + math.cos(a + 0.35) * r * 0.55, cy + math.sin(a + 0.35) * r * 0.55
        d.line([x0, y0, x1, y1], fill=(255, 220, 140, 230), width=5)
    d.ellipse([cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12], fill=(255, 240, 190, 255))
    img = apply_glow(img, gl, blur=20)
    # crisp rings on top so the sigil reads against the nebula
    d2 = ImageDraw.Draw(img)
    for rr, wd in [(r, 4), (r * 0.82, 2), (r * 0.6, 3), (r * 0.34, 2)]:
        d2.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(170, 240, 255), width=wd)
    d2.ellipse([cx - r * 0.12, cy - r * 0.12, cx + r * 0.12, cy + r * 0.12], fill=(255, 244, 200))
    return img

def scene3():
    img = vgrad(W, H, [(0.0, (4, 3, 16)), (0.5, (14, 8, 38)), (1.0, (5, 3, 14))])
    img = ImageChops.screen(img, nebula(W, H, 33, ((120, 50, 40), (20, 80, 120)), 0.7))
    img = stars(img, 380, 43)
    img = sigil(img, 540, 720, 330)
    img = traveller(img, 330, 1880, 0.85)
    bug(img)
    save(img, "scene3.png")

def scene4():
    img = vgrad(W, H, [(0.0, (8, 6, 30)), (0.5, (60, 30, 90)), (1.0, (14, 8, 28))])
    img = ImageChops.screen(img, nebula(W, H, 44, ((255, 170, 90), (120, 90, 220)), 1.0))
    img = stars(img, 300, 54)
    # portal beam
    gl = glow_layer(W, H)
    d = ImageDraw.Draw(gl)
    d.polygon([(430, 0), (650, 0), (720, 1920), (360, 1920)], fill=(255, 230, 170, 200))
    d.polygon([(490, 0), (590, 0), (640, 1920), (440, 1920)], fill=(255, 255, 240, 255))
    img = apply_glow(img, gl, blur=30)
    d2 = ImageDraw.Draw(img)
    d2.polygon([(470, 0), (610, 0), (660, 1920), (420, 1920)], fill=(255, 244, 214))
    # particles in the beam
    rnd = random.Random(99)
    for _ in range(90):
        x = rnd.randint(430, 650); y = rnd.randint(0, 1920)
        r = rnd.randint(2, 6)
        d2.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 200))
    img = traveller(img, 540, 1500, 1.25)
    bug(img)
    spaced_text(img, 1700, "STEP THROUGH", 44, (24, 18, 48), tracking=12)
    save(img, "scene4.png")

def scene5():
    img = vgrad(W, H, [(0.0, (12, 6, 40)), (0.5, (90, 24, 96)), (1.0, (20, 8, 40))])
    img = ImageChops.screen(img, nebula(W, H, 55, ((255, 90, 170), (80, 60, 220)), 1.5))
    img = ImageChops.screen(img, nebula(W, H, 56, ((80, 220, 230), (200, 80, 180)), 1.1))
    img = stars(img, 600, 65)
    # chrome comet
    d = ImageDraw.Draw(img)
    gl = glow_layer(W, H)
    dg = ImageDraw.Draw(gl)
    for i in range(60):
        t = i / 60.0
        x = 180 + t * 620; y = 620 - t * 260
        a = int(220 * (1 - t))
        dg.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255, a))
    img = apply_glow(img, gl, blur=6)
    d = ImageDraw.Draw(img)
    d.ellipse([790, 330, 830, 370], fill=(255, 255, 255))
    # floating rock with traveller (jagged, stone-like)
    d.polygon([(150, 1620), (300, 1598), (450, 1630), (600, 1605), (760, 1625), (900, 1610),
               (860, 1720), (700, 1800), (480, 1790), (300, 1800), (180, 1720)], fill=(10, 6, 22))
    d.polygon([(150, 1620), (300, 1598), (450, 1630), (600, 1605), (760, 1625), (900, 1610),
               (860, 1680), (700, 1695), (480, 1685), (300, 1695), (180, 1680)], fill=(26, 17, 46))
    img = traveller(img, 540, 1620, 0.95)
    bug(img)
    spaced_text(img, 120, "THE NEBULA SEA", 54, (48, 18, 66), tracking=10)
    save(img, "scene5.png")

def scene6():
    img = vgrad(W, H, [(0.0, (6, 14, 34)), (0.55, (20, 50, 80)), (1.0, (8, 10, 26))])
    img = ImageChops.screen(img, nebula(W, H, 66, ((60, 220, 210), (140, 80, 220)), 0.9))
    img = stars(img, 420, 76)
    # twin moons
    d = ImageDraw.Draw(img)
    d.ellipse([180, 180, 300, 300], fill=(235, 245, 255))
    d.ellipse([820, 260, 900, 340], fill=(255, 220, 170))
    # crystal spires
    for (x, y0, y1, wdt, col) in [(200, 700, 1700, 90, (150, 220, 235)), (430, 480, 1700, 120, (190, 240, 255)),
                                  (700, 620, 1700, 100, (120, 200, 220)), (920, 820, 1700, 80, (170, 230, 245))]:
        d.polygon([(x - wdt, y1), (x, y0), (x + wdt, y1)], fill=col)
        d.polygon([(x - wdt, y1), (x, y0), (x, y1)], fill=(70, 110, 150))
    gl = glow_layer(W, H)
    dg = ImageDraw.Draw(gl)
    for (x, y0) in [(430, 480), (700, 620)]:
        dg.ellipse([x - 30, y0 - 30, x + 30, y0 + 30], fill=(180, 240, 255, 255))
    img = apply_glow(img, gl, blur=24)
    d2 = ImageDraw.Draw(img)
    d2.polygon([(0, 1920), (0, 1700), (1080, 1700), (1080, 1920)], fill=(5, 6, 16))
    img = traveller(img, 540, 1700, 0.9)
    bug(img)
    spaced_text(img, 1560, "THE CRYSTAL SPIRES", 40, (190, 240, 255), tracking=8)
    save(img, "scene6.png")

def scene7():
    img = vgrad(W, H, [(0.0, (16, 6, 40)), (0.5, (80, 20, 90)), (1.0, (12, 6, 30))])
    img = ImageChops.screen(img, nebula(W, H, 77, ((255, 70, 180), (90, 140, 255)), 1.1))
    img = stars(img, 460, 87)
    # glowing orb
    gl = glow_layer(W, H)
    d = ImageDraw.Draw(gl)
    d.ellipse([440, 380, 640, 580], fill=(255, 120, 220, 255))
    d.ellipse([490, 430, 590, 530], fill=(255, 255, 255, 255))
    # energy arcs
    rnd = random.Random(5)
    for _ in range(7):
        pts = [(540, 480)]
        x, y = 540, 480
        for _ in range(6):
            x += rnd.randint(-90, 90); y += rnd.randint(60, 140)
            pts.append((x, y))
        d.line(pts, fill=(140, 240, 255, 230), width=5)
    img = apply_glow(img, gl, blur=26)
    # redraw the arcs crisp on top so they read against the pink sky
    rnd = random.Random(5)
    d = ImageDraw.Draw(img)
    for _ in range(7):
        pts = [(540, 480)]
        x, y = 540, 480
        for _ in range(6):
            x += rnd.randint(-90, 90); y += rnd.randint(60, 140)
            pts.append((x, y))
        d.line(pts, fill=(190, 245, 255), width=6)
    d2 = ImageDraw.Draw(img)
    d2.ellipse([480, 420, 600, 540], fill=(255, 235, 250))
    d2.polygon([(0, 1920), (0, 1680), (1080, 1680), (1080, 1920)], fill=(6, 4, 16))
    img = traveller(img, 540, 1680, 1.05)
    bug(img)
    spaced_text(img, 1560, "TAKE THE LIGHT", 44, (255, 200, 235), tracking=10)
    save(img, "scene7.png")

def scene8():
    img = vgrad(W, H, [(0.0, (14, 8, 40)), (0.45, (70, 30, 90)), (0.75, (150, 70, 70)), (1.0, (20, 10, 30))])
    img = ImageChops.screen(img, nebula(W, H, 88, ((255, 180, 90), (120, 80, 220)), 1.0))
    img = stars(img, 420, 98)
    img = ringed_planet(img, 830, 640, 120, (232, 190, 140), (255, 210, 160))
    # golden dawn glow behind traveller
    gl = glow_layer(W, H)
    d = ImageDraw.Draw(gl)
    d.ellipse([340, 900, 740, 1500], fill=(255, 200, 100, 160))
    img = apply_glow(img, gl, blur=60)
    d2 = ImageDraw.Draw(img)
    d2.polygon([(0, 1920), (0, 1560), (180, 1500), (420, 1580), (640, 1490), (860, 1570), (1080, 1510), (1080, 1920)], fill=(8, 5, 18))
    img = sigil(img, 540, 950, 150, col=(255, 220, 130))
    img = traveller(img, 540, 1560, 1.15)
    spaced_text(img, 210, "ASTRAL AGE", 92, (255, 240, 200))
    spaced_text(img, 330, "THE JOURNEY BEGINS", 46, (255, 225, 160), tracking=12)
    d3 = ImageDraw.Draw(img)
    d3.line([380, 400, 700, 400], fill=(255, 210, 140, 200), width=3)
    save(img, "scene8.png")

if __name__ == "__main__":
    scene1(); scene2(); scene3(); scene4()
    scene5(); scene6(); scene7(); scene8()
    print("all 8 scenes rendered")

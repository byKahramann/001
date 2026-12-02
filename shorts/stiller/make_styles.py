"""5 görsel stil önizlemesi: aynı sahne (akyuvarlar kıymığa hücum ediyor) farklı tarzlarda.
Kullanım: python3 make_styles.py <çıktı_klasörü>
"""
import math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
INTER = "/usr/share/fonts/opentype/inter/"
def inter(s, w="Black"): return ImageFont.truetype(INTER + f"Inter-{w}.otf", s)
def serif(s, bold=True): return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif%s.ttf" % ("-Bold" if bold else ""), s)
def mono(s, w="Bold"): return ImageFont.truetype(f"/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-{w}.ttf", s)

def blur_layer(img, layer, amount=0.6, r=10):
    small = layer.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(r)).resize((W, H))
    return Image.blend(img, small, amount) if amount < 1 else Image.composite(small, img, small.convert("L"))

def add_glow(img, draw_fn, strength=1.0):
    g = Image.new("RGB", (W, H)); draw_fn(ImageDraw.Draw(g))
    small = g.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(7)).resize((W, H))
    from PIL import ImageChops
    return ImageChops.add(img, Image.eval(small, lambda v: int(v * strength)))

def splinter(d, tip, L=320, ang=62, w=16, fill=(150, 92, 40), outline=(60, 34, 14), line=(110, 64, 26), owidth=1):
    a = math.radians(ang); bx, by = tip[0] - L * math.cos(a), tip[1] - L * math.sin(a)
    nx, ny = math.sin(a) * w, -math.cos(a) * w
    d.polygon([tip, (bx + nx, by + ny), (bx - nx, by - ny)], fill=fill, outline=outline, width=owidth)
    if line: d.line([tip, (bx, by)], fill=line, width=3)

def cell(d, cx, cy, r, body, nuc, outline=None, ow=4):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=body, outline=outline, width=ow)
    k = r * .42
    for dx, dy in ((-k * .6, -k * .3), (k * .5, -k * .2), (0, k * .55)):  # çok loblu çekirdek (nötrofil)
        d.ellipse([cx + dx - k * .55, cy + dy - k * .5, cx + dx + k * .55, cy + dy + k * .5], fill=nuc)

def centered(d, xy, s, f, fill, **kw): d.text(xy, s, font=f, fill=fill, anchor="mm", **kw)

def caption_words(d, y, words, hi, f, fill, hi_fill, box=None, stroke=0, sc=None, sp=24, pad=36, radius=28, tilt_box=None):
    ws = [d.textlength(w, font=f) for w in words]; total = sum(ws) + sp * (len(ws) - 1); x = W / 2 - total / 2
    if box: d.rounded_rectangle([x - pad, y - f.size * .85, x + total + pad, y + f.size * .85], radius, fill=box)
    for i, (w, wd) in enumerate(zip(words, ws)):
        d.text((x, y), w, font=f, fill=hi_fill if i == hi else fill, anchor="lm", stroke_width=stroke, stroke_fill=sc); x += wd + sp

random.seed(7)
CELLS = [(random.uniform(-1, 1), random.uniform(-1, 1)) for _ in range(8)]

# ---------------------------------------------------------------- 1. NEON KOR
def s1():
    BG, OR, RD = (10, 8, 8), (255, 122, 26), (230, 36, 36)
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    SK = 980
    img = add_glow(img, lambda g: g.ellipse([240, SK - 160, 840, SK + 260], fill=(200, 30, 10)), 0.9); d = ImageDraw.Draw(img)
    d.rectangle([0, SK, W, 1440], fill=(125, 24, 22))
    pts = [(x, SK - 60 * math.exp(-((x - 540) / 210) ** 2)) for x in range(0, W + 1, 10)]
    d.polygon(pts + [(W, SK + 70), (0, SK + 70)], fill=(236, 70, 48)); d.line(pts, fill=OR, width=6)
    tip = (560, SK + 200); d.ellipse([430, SK + 90, 590, SK + 200], fill=(235, 210, 120))
    splinter(d, tip)
    for ox, oy in CELLS: cell(d, 500 + ox * 110, SK + 160 + oy * 60, 30, (245, 240, 235), (170, 90, 200), (255, 122, 26))
    d.rectangle([0, 0, W, 230], fill=BG); d.rectangle([0, 226, W, 236], fill=OR)
    centered(d, (540, 120), "KIYMIK BATINCA NE OLUR?", inter(72), (255, 255, 255))
    centered(d, (540, 620), "AKYUVARLAR", inter(64, "ExtraBold"), (255, 255, 255))
    centered(d, (540, 700), "+ İRİN", inter(56, "ExtraBold"), (255, 214, 140))
    caption_words(d, 1640, ["AKYUVARLAR", "HÜCUM", "EDER"], 1, inter(64), (255, 255, 255), OR, box=(0, 0, 0), stroke=7, sc=(0, 0, 0))
    d.rectangle([0, H - 14, int(W * .62), H], fill=RD)
    return img

# ---------------------------------------------------------------- 2. EDİTORYAL / BELGESEL
def s2():
    BG, INK, RD, MUTE = (22, 18, 16), (240, 232, 220), (214, 58, 38), (140, 128, 116)
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    # film greni
    noise = Image.effect_noise((W // 2, H // 2), 28).resize((W, H)).convert("RGB")
    img = Image.blend(img, noise, 0.06); d = ImageDraw.Draw(img)
    d.text((80, 150), "BÖLÜM 04 / 05", font=mono(30, "Medium"), fill=RD)
    d.line([(80, 200), (1000, 200)], fill=MUTE, width=2)
    d.text((80, 250), "Bağışıklığın", font=serif(96, False), fill=INK)
    d.text((80, 360), "karşı saldırısı.", font=serif(96), fill=INK)
    # çizgisel kesit illüstrasyonu
    SK = 900; cx = 540
    d.rectangle([80, SK, 1000, 1360], outline=MUTE, width=2)
    for k in range(9): d.line([(80, SK + 40 + k * 50), (1000, SK + 40 + k * 50)], fill=(48, 42, 38), width=1)
    pts = [(x, SK - 50 * math.exp(-((x - cx) / 200) ** 2)) for x in range(80, 1001, 10)]
    d.line(pts, fill=INK, width=4)
    d.ellipse([cx - 120, SK + 110, cx + 50, SK + 210], outline=RD, width=4)
    splinter(d, (cx + 20, SK + 220), fill=BG, outline=INK, line=None, owidth=4)
    for ox, oy in CELLS:
        x, y = cx - 30 + ox * 120, SK + 170 + oy * 55
        d.ellipse([x - 26, y - 26, x + 26, y + 26], outline=INK, width=3)
        d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=RD)
    d.line([(cx + 140, SK + 160), (860, SK + 520)], fill=MUTE, width=2)
    d.text((620, SK + 540), "Nötrofil (akyuvar)", font=serif(34, False), fill=INK)
    d.text((620, SK + 585), "fig. 4 — iltihap odağı", font=mono(26, "Light"), fill=MUTE)
    d.text((80, 1620), "Akyuvarlar", font=serif(64), fill=RD)
    d.text((80, 1700), "hücum eder, irin oluşur.", font=serif(64, False), fill=INK)
    return img

# ---------------------------------------------------------------- 3. MİKROSKOP HUD
def s3():
    BG, CY, OR, RD = (6, 10, 14), (90, 220, 210), (255, 140, 40), (240, 60, 60)
    img = Image.new("RGB", (W, H), BG)
    c, R = (540, 880), 470
    view = Image.new("RGB", (W, H), (70, 18, 24)); v = ImageDraw.Draw(view)
    random.seed(3)
    for _ in range(140):  # doku/hücre arka planı
        x, y, r = random.randint(60, 1020), random.randint(400, 1360), random.randint(18, 46)
        v.ellipse([x - r, y - r, x + r, y + r], outline=(110, 34, 38), width=3)
    v.ellipse([400, 760, 640, 920], fill=(225, 200, 120))
    splinter(v, (640, 1020), L=520, w=26)
    for ox, oy in CELLS: cell(v, 520 + ox * 170, 860 + oy * 100, 46, (238, 232, 236), (150, 70, 190))
    view = view.filter(ImageFilter.GaussianBlur(1.2))
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=255)
    vig = Image.new("L", (W, H), 0); ImageDraw.Draw(vig).ellipse([c[0] - R + 60, c[1] - R + 60, c[0] + R - 60, c[1] + R - 60], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(70))
    view = Image.composite(view, Image.new("RGB", (W, H), (0, 0, 0)), vig)
    img = Image.composite(view, img, mask); d = ImageDraw.Draw(img)
    d.ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], outline=CY, width=3)
    for a in range(0, 360, 6):
        L = 26 if a % 30 == 0 else 12; t = math.radians(a)
        d.line([(c[0] + (R + 8) * math.cos(t), c[1] + (R + 8) * math.sin(t)), (c[0] + (R + 8 + L) * math.cos(t), c[1] + (R + 8 + L) * math.sin(t))], fill=CY, width=2)
    d.line([(c[0] - 30, c[1]), (c[0] + 30, c[1])], fill=CY, width=2); d.line([(c[0], c[1] - 30), (c[0], c[1] + 30)], fill=CY, width=2)
    f = mono(30, "Medium")
    d.text((60, 130), "● REC   T+02:14:36", font=f, fill=RD)
    d.text((1020, 130), "400x", font=mono(30, "Bold"), fill=CY, anchor="ra")
    d.text((60, 180), "NUMUNE: DERİ / DERMİS", font=f, fill=CY)
    # etiket kutuları
    for (x, y, tx, ty, lbl, col) in ((360, 760, 120, 300, "[ NÖTROFİL ] 12µm", CY), (600, 820, 700, 300, "[ İRİN ODAĞI ]", OR), (760, 1100, 640, 1420, "[ YABANCI CİSİM ]", RD)):
        d.line([(x, y), (tx + 10, ty + 20)], fill=col, width=2); d.text((tx, ty), lbl, font=mono(32, "Bold"), fill=col)
    d.rectangle([60, 1600, 1020, 1760], outline=CY, width=2)
    d.text((90, 1640), "> AKYUVARLAR HÜCUM EDER", font=mono(46, "ExtraBold"), fill=(255, 255, 255))
    d.text((90, 1700), "> irin oluşur_", font=mono(46, "Medium"), fill=OR)
    # tarama çizgileri
    sl = Image.new("RGB", (W, H)); s = ImageDraw.Draw(sl)
    for y in range(0, H, 4): s.line([(0, y), (W, y)], fill=(255, 255, 255))
    return Image.blend(img, sl, 0.03)

# ---------------------------------------------------------------- 4. FLAT İNFOGRAFİK (açık zemin)
def s4():
    BG, INK, OR, RD, CR = (246, 238, 226), (24, 20, 20), (255, 122, 26), (226, 52, 44), (255, 214, 160)
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 60):
        for y in range(0, H, 60): d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(226, 214, 198))
    d.rounded_rectangle([60, 110, 600, 200], 45, fill=INK); centered(d, (330, 155), "ADIM 4 / 5", inter(44, "ExtraBold"), BG)
    d.text((60, 260), "Akyuvarlar", font=inter(110), fill=INK)
    d.text((60, 385), "saldırıya geçer", font=inter(110), fill=OR)
    # kartvari kesit
    SK, x0, x1 = 950, 80, 1000
    d.rounded_rectangle([x0 + 14, 700 + 14, x1 + 14, 1420 + 14], 48, fill=INK)
    d.rounded_rectangle([x0, 700, x1, 1420], 48, fill=(255, 250, 244), outline=INK, width=6)
    d.rectangle([x0 + 3, SK, x1 - 3, 1360], fill=RD)
    pts = [(x, SK - 70 * math.exp(-((x - 540) / 200) ** 2)) for x in range(x0 + 3, x1 - 2, 8)]
    d.polygon(pts + [(x1 - 3, SK + 80), (x0 + 3, SK + 80)], fill=OR, outline=INK, width=6)
    d.line(pts, fill=INK, width=6)
    d.rounded_rectangle([x0 + 3, 1360, x1 - 3, 1417], 0, fill=RD)
    d.ellipse([400, SK + 100, 600, SK + 220], fill=CR, outline=INK, width=6)
    splinter(d, (580, SK + 240), fill=(140, 86, 40), outline=INK, line=None, owidth=6)
    for ox, oy in CELLS: cell(d, 500 + ox * 140, SK + 175 + oy * 70, 34, (255, 255, 255), INK, INK, 5)
    # etiket rozeti
    d.rounded_rectangle([640, 760, 960, 840], 40, fill=INK); centered(d, (800, 800), "İRİN", inter(44, "ExtraBold"), CR)
    d.line([(700, 840), (560, SK + 130)], fill=INK, width=6)
    # sticker altyazı
    st = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([110, 60, 970, 240], 26, fill=INK)
    centered(sd, (540, 150), "HÜCUM EDER!", inter(96), (255, 255, 255))
    st = st.rotate(-3, resample=Image.BICUBIC)
    img.paste(st, (0, 1520), st)
    return img

# ---------------------------------------------------------------- 5. KİNETİK TİPOGRAFİ
def s5():
    RD, INK, OR, WH = (226, 40, 34), (14, 10, 10), (255, 150, 40), (255, 245, 235)
    img = Image.new("RGB", (W, H), RD); d = ImageDraw.Draw(img)
    d.polygon([(0, 1250), (W, 1050), (W, H), (0, H)], fill=INK)
    big = inter(210)
    rows = [("AKYUVARLAR", INK), ("HÜCUM", WH), ("EDER", OR)]
    y = 260
    for txt, col in rows:
        f = big
        while d.textlength(txt, font=f) > 960: f = inter(f.size - 6)
        d.text((60, y), txt, font=f, fill=col, anchor="la"); y += int(f.size * 1.08)
    # küçük ikon kompozisyonu
    cx, cy = 780, 1500
    d.ellipse([cx - 190, cy - 190, cx + 190, cy + 190], fill=RD)
    splinter(d, (cx + 70, cy + 120), L=330, w=22, fill=(150, 92, 40), outline=INK, line=None, owidth=5)
    for ox, oy in CELLS[:6]: cell(d, cx - 30 + ox * 110, cy + 40 + oy * 70, 30, WH, INK)
    d.text((60, 1420), "İrin", font=inter(110), fill=WH)
    d.text((60, 1540), "oluşur.", font=inter(110), fill=OR)
    d.text((60, 1800), "@kanalin  •  4/5", font=inter(36, "Bold"), fill=(170, 160, 150))
    return img

STYLES = [("1 · Neon Kor", "koyu, parlayan turuncu-kırmızı", s1),
          ("2 · Belgesel", "serif başlık, sinematik, sakin", s2),
          ("3 · Mikroskop", "bilimsel arayüz, laboratuvar", s3),
          ("4 · Flat İnfografik", "açık zemin, kalın çizgi, eğlenceli", s4),
          ("5 · Kinetik Yazı", "dev yazı, yüksek kontrast", s5)]

def make_sheet(styles, out_name):
    frames = []
    for name, desc, fn in styles:
        im = fn(); im.save(f"{OUT}/stil_{name.split()[0]}.png"); frames.append((name, desc, im))

    # karşılaştırma sayfası
    tw, th, gap, top = 432, 768, 36, 170
    sheet = Image.new("RGB", (gap + len(frames) * (tw + gap), top + th + 60), (16, 14, 14)); sd = ImageDraw.Draw(sheet)
    for i, (name, desc, im) in enumerate(frames):
        x = gap + i * (tw + gap)
        sd.text((x, 50), name, font=inter(40, "ExtraBold"), fill=(255, 255, 255))
        sd.text((x, 105), desc, font=inter(24, "Medium"), fill=(180, 170, 160))
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, top))
    sheet.save(f"{OUT}/{out_name}")
    print("ok")

if __name__ == "__main__":
    make_sheet(STYLES, "stiller_karsilastirma.png")

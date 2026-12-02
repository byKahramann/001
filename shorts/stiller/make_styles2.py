"""5 ek görsel stil (6-10). Kullanım: python3 make_styles2.py <çıktı_klasörü>"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import make_styles as M
from make_styles import W, H, inter, serif, mono, splinter, cell, centered, CELLS

M.OUT = sys.argv[1] if len(sys.argv) > 1 else "."
def pixfont(s): return ImageFont.truetype("/usr/share/fonts/opentype/unifont/unifont.otf", s)

# ---------------------------------------------------------------- 6. RETRO VHS
def s6():
    TOP, BOT, PK, CY, YL = (20, 6, 40), (90, 10, 60), (255, 60, 150), (60, 230, 255), (255, 200, 60)
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(TOP[i] + (BOT[i] - TOP[i]) * t) for i in range(3)))
    # gün batımı + perspektif ızgara
    hz = 800
    sun = Image.new("RGB", (W, H)); sd = ImageDraw.Draw(sun)
    for y in range(500, hz):
        t = (y - 500) / (hz - 500); sd.line([(0, y), (W, y)], fill=(255, int(220 - 150 * t), int(60 + 90 * t)))
    m = Image.new("L", (W, H), 0); md = ImageDraw.Draw(m); md.ellipse([290, 500, 790, 1000], fill=255)
    for k in range(6): y0 = 640 + k * 28; md.rectangle([0, y0, W, y0 + 4 + k * 3], fill=0)
    img.paste(sun, (0, 0), m); d = ImageDraw.Draw(img)
    d.rectangle([0, hz, W, H], fill=(14, 4, 28))
    for k in range(1, 16):
        y = hz + (k ** 2) * 4.2; d.line([(0, y), (W, y)], fill=PK, width=2)
    for k in range(-12, 13):
        d.line([(540 + k * 30, hz), (540 + k * 260, H)], fill=PK, width=2)
    # sahne
    SK = 1050
    d.rounded_rectangle([150, SK - 40, 930, SK + 330], 30, fill=(30, 8, 50), outline=CY, width=5)
    d.ellipse([420, SK + 80, 620, SK + 200], fill=YL)
    splinter(d, (600, SK + 230), L=330, fill=(200, 120, 60), outline=(40, 10, 30), line=None)
    for ox, oy in CELLS: cell(d, 510 + ox * 140, SK + 150 + oy * 70, 32, (240, 240, 255), PK, CY, 3)
    # krom başlık + kromatik sapma
    t = Image.new("RGB", (W, H)); td = ImageDraw.Draw(t)
    f = inter(150)
    for dx, col in ((-6, (255, 0, 80)), (6, (0, 200, 255)), (0, (255, 255, 255))):
        layer = Image.new("RGB", (W, H)); ImageDraw.Draw(layer).text((540 + dx, 260), "AKYUVAR", font=f, fill=col, anchor="mm")
        t = ImageChops.lighter(t, layer)
    img = ImageChops.lighter(img, t); d = ImageDraw.Draw(img)
    centered(d, (540, 390), "SALDIRISI", inter(90, "ExtraBold"), YL)
    # VHS HUD
    d.text((60, 90), "▶ PLAY", font=mono(44, "Bold"), fill=(255, 255, 255))
    d.text((1020, 90), "SP  00:09", font=mono(44, "Bold"), fill=(255, 255, 255), anchor="ra")
    d.text((60, 1780), "DEC 02 1987", font=mono(40, "Bold"), fill=(255, 255, 255))
    centered(d, (540, 1550), "HÜCUM EDER, İRİN OLUŞUR", inter(56, "Black"), (255, 255, 255), stroke_width=6, stroke_fill=PK)
    # tarama çizgisi + bozulma bandı
    sl = Image.new("RGB", (W, H)); s = ImageDraw.Draw(sl)
    for y in range(0, H, 3): s.line([(0, y), (W, y)], fill=(0, 0, 0))
    img = Image.blend(img, sl, 0.18)
    band = img.crop((0, 1300, W, 1330)); img.paste(band, (24, 1300))
    noise = Image.effect_noise((W // 3, H // 3), 40).resize((W, H)).convert("RGB")
    return Image.blend(img, noise, 0.05)

# ---------------------------------------------------------------- 7. GAZETE KOLAJ
def torn(w, h, col, seed):
    r = random.Random(seed); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(x, r.randint(0, 14)) for x in range(0, w + 1, 18)] + [(w - r.randint(0, 12), y) for y in range(0, h + 1, 18)]
    pts += [(x, h - r.randint(0, 14)) for x in range(w, -1, -18)] + [(r.randint(0, 12), y) for y in range(h, -1, -18)]
    d.polygon(pts, fill=col); return im

def s7():
    PAPER, INK, RD, OR = (232, 224, 208), (22, 20, 18), (210, 40, 30), (240, 120, 30)
    img = Image.new("RGB", (W, H), (40, 36, 34)); d = ImageDraw.Draw(img)
    # gazete arka planı (sahte metin sütunları)
    news = torn(1000, 1700, PAPER + (255,), 1); nd = ImageDraw.Draw(news)
    nd.text((40, 40), "GÜNLÜK BEDEN", font=serif(64), fill=INK); nd.line([(40, 120), (960, 120)], fill=INK, width=4)
    r = random.Random(5)
    for col in range(3):
        for row in range(60):
            x = 40 + col * 315; y = 150 + row * 25; nd.rectangle([x, y, x + r.randint(200, 290), y + 10], fill=(160, 150, 138))
    news = news.rotate(2, expand=False, resample=Image.BICUBIC); img.paste(news, (40, 110), news)
    # yarım ton (halftone) daire içinde sahne
    hf = Image.new("RGBA", (760, 760), (0, 0, 0, 0)); hd = ImageDraw.Draw(hf)
    hd.ellipse([0, 0, 760, 760], fill=RD + (255,))
    for y in range(0, 760, 22):
        for x in range(0, 760, 22):
            rr = 3 + 7 * (y / 760)
            if (x - 380) ** 2 + (y - 380) ** 2 < 370 ** 2: hd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(150, 20, 20, 255))
    hd.ellipse([250, 300, 480, 450], fill=(250, 220, 140, 255))
    splinter(hd, (470, 520), L=420, w=26, fill=(150, 92, 40), outline=INK, line=None, owidth=5)
    for ox, oy in CELLS: cell(hd, 360 + ox * 150, 380 + oy * 80, 40, (250, 248, 240), INK, INK, 5)
    img.paste(hf, (160, 640), hf)
    # kesik harfler başlığı (fidye notu)
    word = "AKYUVARLAR"; x = 70; r = random.Random(9); d = ImageDraw.Draw(img)
    for ch in word:
        bg, fg = r.choice([(INK, PAPER), (PAPER, INK), (RD, PAPER), (OR, INK)])
        f = r.choice([inter(100), serif(100), mono(96, "ExtraBold")])
        cw = d.textlength(ch, font=f) + 24
        tile = Image.new("RGBA", (int(cw), 140), bg + (255,)); ImageDraw.Draw(tile).text((cw / 2, 70), ch, font=f, fill=fg, anchor="mm")
        tile = tile.rotate(r.uniform(-8, 8), expand=True, resample=Image.BICUBIC)
        img.paste(tile, (x, 300 + r.randint(-14, 14)), tile); x += int(cw) - 2
    d = ImageDraw.Draw(img)
    tape = Image.new("RGBA", (260, 70), (245, 235, 180, 170)).rotate(-20, expand=True)
    img.paste(tape, (680, 600), tape)
    # altyazı şeritleri
    for i, (txt, bg, fg) in enumerate((("hücum eder,", INK, PAPER), ("İRİN OLUŞUR", RD, PAPER))):
        st = torn(720 if i else 560, 130, bg + (255,), 20 + i); ImageDraw.Draw(st).text((40, 65), txt, font=serif(70) if i == 0 else inter(80), fill=fg, anchor="lm")
        st = st.rotate(-3 + i * 5, expand=True, resample=Image.BICUBIC); img.paste(st, (120 + i * 120, 1500 + i * 150), st)
    return img

# ---------------------------------------------------------------- 8. BLUEPRINT / TEKNİK ÇİZİM
def s8():
    BG, LN, WH, OR = (14, 52, 110), (60, 110, 180), (235, 245, 255), (255, 150, 60)
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    for x in range(0, W, 30): d.line([(x, 0), (x, H)], fill=(24, 64, 124) if x % 150 else LN, width=1)
    for y in range(0, H, 30): d.line([(0, y), (W, y)], fill=(24, 64, 124) if y % 150 else LN, width=1)
    d.rectangle([40, 40, W - 40, H - 40], outline=WH, width=4)
    d.text((80, 90), "ŞEMA 04", font=mono(40, "ExtraBold"), fill=OR)
    d.text((80, 150), "AKYUVAR MÜDAHALESİ", font=mono(64, "ExtraBold"), fill=WH)
    SK = 860
    pts = [(x, SK - 60 * math.exp(-((x - 540) / 200) ** 2)) for x in range(100, 981, 8)]
    d.line(pts, fill=WH, width=4); d.line([(100, SK + 80), (980, SK + 80)], fill=WH, width=2)
    for x in range(100, 981, 40): d.line([(x, SK + 80), (x + 30, SK + 110)], fill=LN, width=2)
    d.ellipse([400, SK + 110, 620, SK + 240], outline=OR, width=4)
    for k in range(0, 360, 20):  # kesikli
        a = math.radians(k); d.arc([380, SK + 90, 640, SK + 260], k, k + 10, fill=OR, width=2)
    splinter(d, (600, SK + 270), L=380, fill=BG, outline=WH, line=None, owidth=4)
    for ox, oy in CELLS:
        x, y = 510 + ox * 130, SK + 175 + oy * 60
        d.ellipse([x - 28, y - 28, x + 28, y + 28], outline=WH, width=3); d.line([(x - 10, y), (x + 10, y)], fill=WH, width=2)
    # ölçü çizgileri
    d.line([(400, SK + 330), (620, SK + 330)], fill=OR, width=3)
    for x in (400, 620): d.line([(x, SK + 315), (x, SK + 345)], fill=OR, width=3)
    centered(d, (510, SK + 375), "≈ 2 mm", mono(36, "Bold"), OR)
    for (x, y, tx, ty, lbl) in ((450, SK + 160, 140, SK + 520, "A  NÖTROFİL"), (560, SK + 200, 640, SK + 520, "B  İRİN"), (470, SK + 40, 700, 520, "C  KIYMIK")):
        d.line([(x, y), (tx + 20, ty)], fill=WH, width=2); d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=WH)
        d.text((tx, ty + 10 if ty > y else ty - 50), lbl, font=mono(38, "Bold"), fill=WH)
    # başlık bloğu
    d.rectangle([80, 1560, 1000, 1820], outline=WH, width=3); d.line([(80, 1640), (1000, 1640)], fill=WH, width=2)
    d.text((110, 1575), "ADIM 4/5   ÖLÇEK 1:50", font=mono(34, "Medium"), fill=LN)
    d.text((110, 1665), "Akyuvarlar hücum eder,", font=mono(48, "ExtraBold"), fill=WH)
    d.text((110, 1735), "irin oluşur.", font=mono(48, "ExtraBold"), fill=OR)
    return img

# ---------------------------------------------------------------- 9. PİKSEL / 8-BIT
def s9():
    S = 6; w, h = W // S, H // S  # 180x320 düşük çözünürlük, sonra büyüt
    BG, SK1, SK2, RD, WH, INK, YL = (20, 16, 32), (230, 140, 90), (160, 40, 40), (210, 40, 40), (245, 245, 245), (10, 8, 16), (250, 210, 90)
    im = Image.new("RGB", (w, h), BG); d = ImageDraw.Draw(im)
    random.seed(2)
    for _ in range(60): x, y = random.randrange(w), random.randrange(0, 120); d.point((x, y), fill=(90, 80, 130))
    SKY = 150
    d.rectangle([0, SKY, w, h], fill=SK2)
    for x in range(w):
        bump = int(8 * math.exp(-((x - 90) / 34) ** 2)); d.line([(x, SKY - bump), (x, SKY + 10)], fill=SK1)
    for x in range(0, w, 12): d.point((x + 3, SKY + 30), fill=(120, 30, 30)); d.point((x + 8, SKY + 55), fill=(120, 30, 30))
    d.rectangle([70, SKY + 20, 100, SKY + 34], fill=YL)
    d.line([(98, SKY + 42), (78, SKY - 10)], fill=(150, 92, 40), width=3); d.line([(98, SKY + 42), (78, SKY - 10)], fill=(200, 140, 80), width=1)
    for ox, oy in CELLS:  # piksel akyuvarlar
        cx, cy = int(84 + ox * 22), int(SKY + 28 + oy * 10)
        d.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], fill=WH); d.rectangle([cx - 4, cy - 4, cx + 4, cy + 4], outline=INK)
        d.point([(cx - 1, cy - 1), (cx + 1, cy), (cx, cy + 1)], fill=(150, 70, 190))
    # can barı
    d.rectangle([10, 40, 90, 50], outline=WH); d.rectangle([11, 41, 40, 49], fill=RD)
    im = im.resize((W, H), Image.NEAREST); d = ImageDraw.Draw(im)
    f = pixfont(32)
    d.text((60, 100), "KIYMIK HP", font=pixfont(48), fill=WH)
    d.text((620, 250), "x8", font=pixfont(96), fill=YL)
    centered(d, (540, 520), "LEVEL 4", pixfont(80), YL)
    centered(d, (540, 640), "AKYUVAR SALDIRISI!", pixfont(80), WH, stroke_width=6, stroke_fill=INK)
    # RPG diyalog kutusu
    d.rectangle([50, 1480, 1030, 1840], fill=INK); d.rectangle([62, 1492, 1018, 1828], outline=WH, width=6)
    d.text((100, 1530), "AKYUVARLAR hücum eder,", font=pixfont(64), fill=WH)
    d.text((100, 1620), "İRİN oluşur.", font=pixfont(64), fill=YL)
    d.polygon([(960, 1770), (990, 1770), (975, 1795)], fill=WH)
    return im

# ---------------------------------------------------------------- 10. YUMUŞAK 3D / KİL
def ball(img, cx, cy, r, base, light=1.0):
    """Basit küresel gölgelendirme ile '3D' top."""
    size = int(r * 2); b = Image.new("RGBA", (size, size), (0, 0, 0, 0)); px = b.load()
    for y in range(size):
        for x in range(size):
            dx, dy = (x - r) / r, (y - r) / r; dd = dx * dx + dy * dy
            if dd <= 1:
                nz = math.sqrt(1 - dd); l = max(0, (-dx * .45 - dy * .55 + nz * .7)) * light
                spec = max(0, l - .82) * 4
                px[x, y] = tuple(min(255, int(base[i] * (0.45 + 0.7 * l) + 255 * spec)) for i in range(3)) + (255,)
    img.paste(b, (int(cx - r), int(cy - r)), b)

def s10():
    TOP, BOT = (255, 232, 214), (255, 190, 160)
    img = Image.new("RGB", (W, H)); d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(TOP[i] + (BOT[i] - TOP[i]) * t) for i in range(3)))
    # yumuşak gölge
    sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).ellipse([180, 1340, 900, 1440], fill=120)
    img = Image.composite(Image.new("RGB", (W, H), (190, 120, 100)), img, sh.filter(ImageFilter.GaussianBlur(30)))
    # deri bloğu (katmanlı, yuvarlatılmış)
    for i, (col, y0) in enumerate((((200, 60, 60), 980), ((240, 130, 100), 900))):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle([160, y0, 920, 1380], 90, fill=col + (255,))
        img.paste(lay, (0, 0), lay)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([190, 915, 890, 960], 22, fill=(255, 180, 150))  # parlama
    ball(img, 540, 1100, 110, (255, 220, 130), 1.0)
    splinter(d, (620, 1180), L=420, w=26, fill=(180, 110, 60), outline=(120, 70, 30), line=(220, 160, 100), owidth=3)
    for ox, oy in CELLS:
        cx, cy = 520 + ox * 170, 1120 + oy * 90; ball(img, cx, cy, 44, (250, 250, 255))
        d = ImageDraw.Draw(img)
        for dx, dy in ((-10, -6), (9, -4), (0, 10)): d.ellipse([cx + dx - 9, cy + dy - 8, cx + dx + 9, cy + dy + 8], fill=(170, 100, 210))
        d.ellipse([cx - 14, cy + 14, cx - 6, cy + 20], fill=(80, 40, 60)); d.ellipse([cx + 6, cy + 14, cx + 14, cy + 20], fill=(80, 40, 60))  # sevimli gözler
    d = ImageDraw.Draw(img)
    centered(d, (540, 330), "Akyuvarlar", inter(120), (90, 30, 40))
    centered(d, (540, 470), "iş başında!", inter(120), (235, 80, 50))
    d.rounded_rectangle([300, 600, 780, 690], 45, fill=(255, 255, 255)); centered(d, (540, 645), "4. adım · iltihap", inter(40, "Bold"), (200, 90, 70))
    d.rounded_rectangle([90, 1560, 990, 1760], 60, fill=(255, 250, 245))
    centered(d, (540, 1625), "Hücum eder,", inter(68, "ExtraBold"), (90, 30, 40))
    centered(d, (540, 1705), "irin oluşur.", inter(68, "ExtraBold"), (235, 80, 50))
    return img

STYLES2 = [("6 · Retro VHS", "80'ler, neon, kaset bozulması", s6),
           ("7 · Gazete Kolaj", "kesik harfler, yarım ton, kâğıt", s7),
           ("8 · Blueprint", "teknik çizim, ölçü, mühendislik", s8),
           ("9 · Piksel / 8-bit", "retro oyun, RPG diyalog kutusu", s9),
           ("10 · Yumuşak 3D", "pastel, sevimli karakterler", s10)]

if __name__ == "__main__":
    M.make_sheet(STYLES2, "stiller_karsilastirma_2.png")

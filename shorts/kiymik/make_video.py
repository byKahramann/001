"""Kıymık shorts videosu: 1080x1920, 30fps, siyah/turuncu/kırmızı tema."""
import math, re, subprocess, sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DIR = sys.argv[1]
DUR = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{DIR}/voice.mp3"]).decode())
N = int(math.ceil(DUR * FPS)) + 6

BLACK = (10, 8, 8); ORANGE = (255, 122, 26); RED = (230, 36, 36); DARKRED = (120, 14, 18)
WHITE = (255, 255, 255); YEL = (255, 214, 140)
F = "/usr/share/fonts/opentype/inter/"
font = lambda s, w="Black": ImageFont.truetype(F + f"Inter-{w}.otf", s)
F_TITLE, F_CAP, F_LBL, F_SMALL = font(72), font(76), font(46, "ExtraBold"), font(34, "Bold")

def tr_upper(s): return s.replace("i", "İ").replace("ı", "I").upper()

# --- altyazı zamanlaması (SRT cümleleri -> kelime grupları) ---
def ts(t):
    h, m, s = t.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
srt = open(f"{DIR}/voice.srt", encoding="utf-8").read().strip().split("\n\n")
words = []  # (word, start, end)
sentences = []
for block in srt:
    lines = block.splitlines()
    a, b = [ts(x.strip()) for x in lines[1].split("-->")]
    text = " ".join(lines[2:]); ws = text.split()
    sentences.append((a, b))
    tot = sum(len(w) + 2 for w in ws); t = a
    for w in ws:
        d = (b - a) * (len(w) + 2) / tot; words.append((w, t, t + d)); t += d
groups, cur = [], []
for i, w in enumerate(words):
    _m = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    if cur and _m.textlength(" ".join(tr_upper(x[0]) for x in cur + [w]), font=F_CAP) > 880:
        groups.append(cur); cur = []
    cur.append(w)
    if len(cur) == 3 or re.search(r"[.?,!]$", w[0]) or i == len(words) - 1:
        groups.append(cur); cur = []


# --- yardımcılar ---
ease = lambda x: 1 - (1 - max(0, min(1, x))) ** 3
def scene_t(t, i):
    a, b = sentences[i]; return (t - a) / (b - a)
def text_c(d, xy, s, f, fill, stroke=6, sc=BLACK):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sc)

SKIN_Y = 900  # deri yüzeyi
random.seed(4)
cells = [(random.uniform(-1, 1), random.uniform(0.2, 1)) for _ in range(9)]

def draw_skin(d, t, swell, redness):
    # dermis
    d.rectangle([0, SKIN_Y, W, 1400], fill=(70 + int(60 * redness), 22, 20))
    # epidermis (şişlik ile tümsek)
    pts = []
    for x in range(0, W + 1, 12):
        bump = swell * 70 * math.exp(-((x - 540) / 210) ** 2)
        pts.append((x, SKIN_Y - bump))
    d.polygon(pts + [(W, SKIN_Y + 70), (0, SKIN_Y + 70)],
              fill=(200 + int(40 * redness), 120 - int(60 * redness), 80 - int(40 * redness)))
    d.line(pts, fill=ORANGE, width=6)
    for k in range(6):  # gözenek/çizgiler
        x = 90 + k * 180; d.line([(x, SKIN_Y + 140), (x + 40, SKIN_Y + 260)], fill=(110, 30, 28), width=4)
    d.text((40, 1360), "EPİDERMİS / DERMİS", font=F_SMALL, fill=(150, 70, 50), anchor="lm")

def splinter(d, depth):
    # depth: 1 = tam içerde, 0 = dışarıda; açılı odun parçası
    ang = math.radians(62); L = 300
    tipx, tipy = 560, SKIN_Y - 40 + 270 * depth
    bx, by = tipx - L * math.cos(ang), tipy - L * math.sin(ang)
    nx, ny = math.sin(ang) * 14, -math.cos(ang) * 14
    d.polygon([(tipx, tipy), (bx + nx, by + ny), (bx - nx, by - ny)], fill=(150, 92, 40), outline=(60, 34, 14))
    d.line([(tipx, tipy), (bx, by)], fill=(110, 64, 26), width=3)
    return tipx, tipy

def warn_tri(d, cx, cy, s, col):
    d.polygon([(cx, cy - s), (cx - s, cy + s * .8), (cx + s, cy + s * .8)], outline=col, width=8)
    text_c(d, (cx, cy + 14), "!", font(int(s * 1.1)), col, 0)

def frame(fi):
    t = fi / FPS
    img = Image.new("RGB", (W, H), BLACK)
    glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    d = ImageDraw.Draw(img)
    sc = max([i for i, (a, b) in enumerate(sentences) if t >= a - 0.05] or [0])
    p = scene_t(t, sc)

    swell = redness = 0.0; depth = 1.0
    if sc == 0: depth = ease(p * 2.2)
    if sc >= 2: swell = ease(p) if sc == 2 else 1; redness = swell
    if sc == 4: depth = 1 - 0.82 * ease(p * 1.1); swell = 1 - 0.7 * ease(p); redness = swell

    # kırmızı iltihap parıltısı
    if redness > 0:
        r = 260 + 30 * math.sin(t * 8)
        g.ellipse([540 - r, SKIN_Y + 60 - r * .6, 540 + r, SKIN_Y + 60 + r * .6], fill=(int(220 * redness), 20, 10))
    if sc == 1:
        r = 120 + 60 * ((t * 2) % 1)
        g.ellipse([540 - r, SKIN_Y + 100 - r, 540 + r, SKIN_Y + 100 + r], outline=RED, width=18)
    if redness > 0 or sc == 1:
        small = glow.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(8)).resize((W, H))
        img = Image.blend(img, small, 0.55)
    d = ImageDraw.Draw(img)

    draw_skin(d, t, swell, redness)
    tip = splinter(d, depth)

    # irin cebi + akyuvarlar
    if sc == 3 or (sc == 4 and p < .6):
        pus = ease(p) if sc == 3 else 1 - ease(p / .6)
        rr = 70 * pus
        d.ellipse([tip[0] - 60 - rr, tip[1] - 40 - rr * .7, tip[0] - 60 + rr, tip[1] - 40 + rr * .7], fill=(235, 210, 120))
        if sc == 3:
            for k, (ox, oy) in enumerate(cells):
                q = ease(p * 1.4 - k * 0.05)
                sx, sy = 540 + ox * 520, 1380
                cx = sx + (tip[0] - 60 + ox * 60 - sx) * q; cy = sy + (tip[1] - 40 + oy * 40 - sy) * q
                d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(245, 240, 235), outline=ORANGE, width=4)
                d.ellipse([cx - 12, cy - 9, cx + 10, cy + 11], fill=(170, 90, 200))

    # sahne etiketleri
    if sc == 0:
        s = 1 + 0.15 * max(0, 1 - p * 3) * math.sin(t * 60)
        text_c(d, (540 + 8 * math.sin(t * 70) * max(0, 1 - p * 2), 560), "KIYMIK!", font(int(150 * s)), RED, 10)
    if sc == 1:
        warn_tri(d, 540, 520, 70, ORANGE); text_c(d, (540, 680), "YABANCI CİSİM", F_LBL, WHITE)
    if sc == 2:
        a = ease(p * 3); text_c(d, (300, 600), "KIZARIKLIK", F_LBL, (255, int(122 * a), int(26 * a)) if a > .5 else RED)
        text_c(d, (790, 600), "ŞİŞLİK", F_LBL, ORANGE)
        d.line([(300, 640), (440, SKIN_Y - 40)], fill=RED, width=5); d.line([(790, 640), (600, SKIN_Y - 60)], fill=ORANGE, width=5)
    if sc == 3:
        text_c(d, (540, 560), "AKYUVARLAR", F_LBL, WHITE); text_c(d, (540, 630), "+ İRİN", F_LBL, YEL)
    if sc == 4:
        day = 1 + int(min(1, p * 1.1) * 6)
        text_c(d, (540, 540), f"{day}. GÜN", font(110), ORANGE, 8)
        text_c(d, (540, 650), "DERİ YENİLENİR ↑", F_LBL, WHITE)
        if p > 0.75:
            d.rounded_rectangle([100, 1440, 980, 1500], 14, fill=DARKRED)
            text_c(d, (540, 1470), "Derin ya da iltihaplıysa doktora başvur", F_SMALL, WHITE, 0)

    # üst bant
    d.rectangle([0, 0, W, 230], fill=BLACK)
    d.rectangle([0, 226, W, 236], fill=ORANGE)
    text_c(d, (540, 120), "KIYMIK BATINCA NE OLUR?", F_TITLE, WHITE, 0)
    # ilerleme çubuğu
    d.rectangle([0, H - 14, int(W * min(1, t / DUR)), H], fill=RED)

    # altyazı
    gi = next((i for i, g in enumerate(groups) if g[0][1] - 0.05 <= t < (groups[i + 1][0][1] if i + 1 < len(groups) else 99)), None)
    if gi is not None and t >= groups[0][0][1] - 0.05:
        grp = groups[gi]; toks = [tr_upper(w[0]) for w in grp]
        widths = [d.textlength(x, font=F_CAP) for x in toks]; sp = 26
        total = sum(widths) + sp * (len(toks) - 1)
        pop = 1 + 0.0 * (t - grp[0][1])
        x = 540 - total / 2; y = 1640
        d.rounded_rectangle([x - 40, y - 80, x + total + 40, y + 80], 30, fill=(0, 0, 0))
        for (w, a, b), s, wd in zip(grp, toks, widths):
            col = ORANGE if a <= t < b else WHITE
            d.text((x, y), s, font=F_CAP, fill=col, anchor="lm", stroke_width=7, stroke_fill=BLACK); x += wd + sp
    return img

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", f"{DIR}/voice.mp3",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "160k", "-af", "apad", "-shortest", "-movflags", "+faststart", f"{DIR}/kiymik_shorts.mp4"],
                      stdin=subprocess.PIPE)
for i in range(N):
    ff.stdin.write(frame(i).tobytes())
ff.stdin.close(); ff.wait()
for tt in (1.0, 4.0, 7.0, 10.0, 13.8):
    frame(int(tt * FPS)).resize((540, 960)).save(f"{DIR}/prev_{tt}.png")
print("ok", DUR, len(groups))

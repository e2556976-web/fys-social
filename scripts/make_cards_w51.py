# -*- coding: utf-8 -*-
"""2026-W51 免費圖卡：審美圖鑑01幕後（BTS01）、戒指打光圖解（L02）。
純程式繪製，不呼叫任何付費生成。輸出 1080x1350 JPEG（IG 4:5）。"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "media", "2026-W51")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350
BG = (14, 14, 16)
FG = (236, 233, 226)
DIM = (150, 147, 140)
GOLD = (214, 178, 110)
F = "/usr/share/fonts/opentype/noto/"
def serif(s): return ImageFont.truetype(F + "NotoSerifCJK-Bold.ttc", s, index=3)
def sans(s, w="Regular"): return ImageFont.truetype(F + f"NotoSansCJK-{w}.ttc", s, index=3)

def base(series, page=None):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((60, 48), series, font=sans(26), fill=DIM)
    if page: d.text((W - 60, 48), page, font=sans(26, "Bold"), fill=DIM, anchor="ra")
    d.text((W // 2, H - 60), "F.Y.Studio 飛魚工作室", font=sans(22), fill=(90, 88, 84), anchor="ms")
    return im, d

def center(d, y, text, font, fill=FG, spacing=14):
    d.multiline_text((W // 2, y), text, font=font, fill=fill, anchor="ma", align="center", spacing=spacing)

def thumb(path, size):
    im = Image.open(os.path.join(ROOT, path)).convert("RGB")
    # E01 卡片內圖區大約在中段，裁出畫面部分
    w, h = im.size
    im = im.crop((int(w * .22), int(h * .1), int(w * .78), int(h * .655)))
    im.thumbnail(size); return im

# ---------------- BTS01 ----------------
S = "Allen 審美圖鑑・幕後"
im, d = base(S)
center(d, 150, "審美圖鑑 01 幕後", sans(34), DIM)
center(d, 210, "一段提示詞\n其實只有 4 個零件", serif(78), spacing=24)
t = thumb("media/2026-W50/E01_ig_1.jpg", (520, 640))
im.paste(t, ((W - t.width) // 2, 470))
center(d, 470 + t.height + 40, "以《星夜》× 浮世繪為例", sans(32), DIM)
im.save(os.path.join(OUT, "BTS01_1.jpg"), quality=92)

im, d = base(S, "01")
center(d, 130, "4 個零件", serif(64))
parts = [
    ("① 保留構圖", "點名畫裡的元素和位置", "「左側像火焰扭動的絲柏樹、十一顆星、\n右上角一彎新月、山腳的小村莊」"),
    ("② 換一套語言", "線條、色塊、主色", "「墨線輪廓、平塗色塊、\n普魯士藍和靛藍為主調」"),
    ("③ 材質質感", "讓它像真的被印出來", "「木紋與和紙纖維、輕微錯版的\n套色印刷感、褪色的古舊紙張」"),
    ("④ 排除", "最容易被忘記的一段", "「畫面中不要有任何文字、\n印章、落款或簽名」"),
]
y = 260
for title, sub, quote in parts:
    d.rounded_rectangle((70, y, W - 70, y + 230), 18, outline=(60, 58, 54), width=2)
    d.text((110, y + 30), title, font=serif(44), fill=GOLD)
    d.text((110 + d.textlength(title, font=serif(44)) + 24, y + 44), sub, font=sans(28), fill=DIM)
    d.multiline_text((110, y + 108), quote, font=sans(30), fill=FG, spacing=10)
    y += 255
im.save(os.path.join(OUT, "BTS01_2.jpg"), quality=92)

im, d = base(S, "02")
center(d, 130, "換風格，只要換 ② 和 ③", serif(60))
center(d, 225, "① 構圖和 ④ 排除整段不動，直接複製", sans(32), DIM)
xs = [60, 380, 700]
for i, (p, name) in enumerate(zip(["E01_ig_1", "E01_ig_2", "E01_ig_3"], ["浮世繪", "包豪斯", "彌散漸變"])):
    t = thumb(f"media/2026-W50/{p}.jpg", (320, 420))
    im.paste(t, (xs[i] + (320 - t.width) // 2, 340))
    d.text((xs[i] + 160, 340 + t.height + 24), name, font=serif(38), fill=FG, anchor="ma")
center(d, 1000, "完整三段提示詞在《審美圖鑑 01》串文\n存起來，下次換一幅畫也能用", sans(34), FG, spacing=16)
im.save(os.path.join(OUT, "BTS01_3.jpg"), quality=92)

# ---------------- L02 戒指打光 ----------------
S = "Allen 精品影像・打光圖解"

def ring(d, cx, cy, r=110, glow=None):
    # 俯視：戒圈＋主石
    d.ellipse((cx - r, cy - r * .55, cx + r, cy + r * .55), outline=(200, 196, 188), width=16)
    d.polygon([(cx, cy - r * .55 - 60), (cx - 36, cy - r * .55 - 18), (cx, cy - r * .55 + 14), (cx + 36, cy - r * .55 - 18)],
              fill=(230, 236, 245), outline=(255, 255, 255))

def light(d, box, label, color=(255, 240, 210), active=True):
    col = color if active else (70, 68, 64)
    d.rectangle(box, fill=col)
    x = (box[0] + box[2]) / 2; y = box[3] + 16
    d.text((x, y), label, font=sans(26, "Medium"), fill=FG if active else DIM, anchor="ma")

def arrow(d, a, b, col=GOLD):
    d.line([a, b], fill=col, width=4)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    for s in (-0.45, 0.45):
        d.line([b, (b[0] - 24 * math.cos(ang + s), b[1] - 24 * math.sin(ang + s))], fill=col, width=4)

def diagram(active):
    """俯視佈光圖。active: set of 'key','rim','spot','card'"""
    layer = Image.new("RGB", (W, 620), (20, 20, 23)); d = ImageDraw.Draw(layer)
    cx, cy = W // 2, 330
    ring(d, cx, cy)
    d.text((cx, cy + 90), "戒指", font=sans(24), fill=DIM, anchor="ma")
    light(d, (cx - 220, 40, cx + 220, 90), "上方大柔光", active="key" in active)
    light(d, (90, 200, 120, 430), "", active="rim" in active)
    light(d, (W - 120, 200, W - 90, 430), "", active="rim" in active)
    d.text((105, 445), "條燈", font=sans(26, "Medium"), fill=FG if "rim" in active else DIM, anchor="ma")
    d.text((W - 105, 445), "條燈", font=sans(26, "Medium"), fill=FG if "rim" in active else DIM, anchor="ma")
    d.ellipse((cx + 230, 520, cx + 270, 560), fill=(255, 250, 235) if "spot" in active else (70, 68, 64))
    d.text((cx + 250, 570), "小聚光", font=sans(26, "Medium"), fill=FG if "spot" in active else DIM, anchor="ma")
    d.rectangle((cx - 300, 520, cx - 200, 540), fill=(5, 5, 6), outline=(120, 118, 112) if "card" in active else (60, 58, 54), width=2)
    d.text((cx - 250, 556), "黑卡", font=sans(26, "Medium"), fill=FG if "card" in active else DIM, anchor="ma")
    d.text((W - 30, 600), "俯視示意", font=sans(20), fill=(90, 88, 84), anchor="rs")
    if "key" in active: arrow(d, (cx, 142), (cx, cy - 135))
    if "rim" in active:
        arrow(d, (140, 300), (cx - 140, cy - 10)); arrow(d, (W - 140, 300), (cx + 140, cy - 10))
    if "spot" in active: arrow(d, (cx + 240, 510), (cx + 30, cy - 120))
    return layer

im, d = base(S)
center(d, 140, "戒指拍起來會不會「閃」\n看這三盞燈", serif(72), spacing=22)
im.paste(diagram({"key", "rim", "spot", "card"}), (0, 420))
center(d, 1110, "金屬不是被照亮的，\n它是在「反射」周圍的東西", sans(36), GOLD, spacing=14)
im.save(os.path.join(OUT, "L02_1.jpg"), quality=92)

pages = [
    ("01", "上方一大片柔光", {"key"}, "戒圈上出現一條乾淨、連續的亮帶。\n金屬會照出它看到的光源，\n所以光要大、要乾淨，不要點狀。"),
    ("02", "左右兩條窄條燈", {"rim"}, "戒圈邊緣各多一條細亮線，\n形狀被描出來，跟背景分開。\n條燈越窄，亮線越銳利。"),
    ("03", "一盞小而硬的聚光", {"spot", "card"}, "直打主石，切面才會出現彩色火光。\n光越小越硬，閃點越銳利；\n旁邊放黑卡，金屬才有黑白對比。"),
]
for no, title, act, body in pages:
    im, d = base(S, no)
    center(d, 140, title, serif(70))
    im.paste(diagram(act), (0, 300))
    center(d, 990, body, sans(36), FG, spacing=18)
    im.save(os.path.join(OUT, f"L02_{int(no) + 1}.jpg"), quality=92)

im, d = base(S, "04")
center(d, 380, "下次拍戒指，先問自己：", sans(40), DIM)
center(d, 480, "亮帶在哪？\n邊線在哪？\n閃點在哪？", serif(84), spacing=36)
center(d, 950, "三個都有，才會像精品廣告\n你最常卡在哪一個？", sans(38), FG, spacing=16)
im.save(os.path.join(OUT, "L02_5.jpg"), quality=92)
print("done")

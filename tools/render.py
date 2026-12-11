#!/usr/bin/env python3
"""ChamberMate carousel renderer.

Usage: python3 tools/render.py posts/DATE/post.json posts/DATE
Writes 01.jpg, 02.jpg ... (1080x1350 JPEG) and contact.jpg into the output folder.

Slide types (field "type"):
  cover   kicker, title, subtitle, tagline, swipe            (dark)
  list    kicker, title, items[], mark ("tick"|"dash"), quote, note
  cards   kicker, title, cards[{label, text}]
  steps   kicker, title, steps[{head, body}]
  offer   kicker, title, big_label, big, rows[{big, small}]  (dark)
  cta     kicker, title, contacts[{label, value}], tagline   (dark)
Any slide may set "dark": true/false to override the default background.
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
M = 80
FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")

BG = (246, 241, 231)
NAVY = (16, 32, 54)
NAVY2 = (28, 48, 76)
SOFT = (88, 98, 116)
TEAL = (31, 111, 107)
GOLD = (176, 138, 52)
CARD = (255, 252, 246)
LINE = (222, 213, 196)
RED = (190, 80, 70)
CREAM = (245, 239, 227)
PALE = (190, 198, 212)

SERIF = "playfair-display-latin-700-normal.woff"
SERIF_I = "playfair-display-latin-700-italic.woff"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), int(size))


def I(weight, size):
    return F(f"Inter-{weight}.otf", size)


def wrap(d, text, font, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def para(d, x, y, text, font, fill, maxw, lh=1.32):
    for ln in wrap(d, text, font, maxw):
        d.text((x, y), ln, font=font, fill=fill)
        y += int(font.size * lh)
    return y


def frame(n, total, kicker, dark):
    im = Image.new("RGB", (W, H), NAVY if dark else BG)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([M, 70, M + 52, 122], radius=12, fill=TEAL)
    d.text((M + 12, 66), "C", font=F(SERIF, 44), fill=(255, 255, 255))
    d.text((M + 68, 74), "ChamberMate", font=F(SERIF, 36), fill=CREAM if dark else NAVY)
    if kicker:
        fo = I("SemiBold", 24)
        k = kicker.upper()
        d.text((W - M - d.textlength(k, font=fo), 88), k, font=fo, fill=GOLD)
    d.line([M, H - 120, W - M, H - 120], fill=(40, 58, 84) if dark else LINE, width=2)
    col = (170, 180, 196) if dark else SOFT
    fo = I("Medium", 26)
    d.text((M, H - 95), "@chambermate.in  ·  chambermate.in", font=fo, fill=col)
    t = f"{n} / {total}"
    d.text((W - M - d.textlength(t, font=fo), H - 95), t, font=fo, fill=col)
    return im, d


def title(d, y, text, size, dark):
    return para(d, M, y, text, F(SERIF, size), CREAM if dark else NAVY, W - 2 * M, 1.18)


def tick(d, x, y):
    d.ellipse([x, y, x + 40, y + 40], fill=TEAL)
    d.line([x + 10, y + 21, x + 18, y + 29, x + 31, y + 12], fill=(255, 255, 255), width=5, joint="curve")


def s_cover(s, d, k, dark):
    y = title(d, 250, s["title"], 98 * k, dark)
    if s.get("subtitle"):
        y = para(d, M, y + 40, s["subtitle"], I("Regular", 40 * k), PALE if dark else SOFT, W - 2 * M, 1.35)
    if s.get("tagline"):
        d.text((M, y + 50), s["tagline"], font=F(SERIF_I, 56 * k), fill=GOLD)
        y += 50 + 80 * k
    if s.get("swipe", True):
        d.text((M, H - 230), s.get("swipe_text", "Swipe to see how it works  →"), font=I("SemiBold", 36), fill=GOLD)
        y = max(y, H - 230)
    return y


def s_list(s, d, k, dark):
    y = title(d, 200, s["title"], 76 * k, dark) + 55
    fo = I("Regular", 42 * k)
    for it in s["items"]:
        if s.get("mark", "tick") == "tick":
            tick(d, M, y + 4)
        else:
            d.rounded_rectangle([M + 6, y + 18, M + 40, y + 26], radius=4, fill=RED)
        y = para(d, M + 70, y, it, fo, CREAM if dark else NAVY, W - 2 * M - 70) + int(34 * k)
    if s.get("quote"):
        y = para(d, M, y + 20, s["quote"], F(SERIF_I, 46 * k), GOLD if dark else TEAL, W - 2 * M, 1.25)
    if s.get("note"):
        fo = I("Regular", 32 * k)
        lines = wrap(d, s["note"], fo, W - 2 * M - 70)
        h = len(lines) * int(fo.size * 1.35) + 50
        d.rounded_rectangle([M, y + 20, W - M, y + 20 + h], radius=18, fill=NAVY2 if dark else CARD, outline=None if dark else LINE, width=2)
        yy = y + 45
        for ln in lines:
            d.text((M + 35, yy), ln, font=fo, fill=PALE if dark else SOFT)
            yy += int(fo.size * 1.35)
        y += 20 + h
    return y


def s_cards(s, d, k, dark):
    y = title(d, 200, s["title"], 76 * k, dark) + 45
    fo = I("Regular", 38 * k)
    for c in s["cards"]:
        lines = wrap(d, c["text"], fo, W - 2 * M - 80)
        h = int(100 * k) + len(lines) * int(fo.size * 1.36)
        d.rounded_rectangle([M, y, W - M, y + h], radius=20, fill=NAVY2 if dark else CARD, outline=None if dark else LINE, width=2)
        d.rectangle([M, y + 20, M + 8, y + h - 20], fill=TEAL)
        d.text((M + 40, y + 28), c["label"].upper(), font=I("SemiBold", 26 * k), fill=GOLD)
        yy = y + int(72 * k)
        for ln in lines:
            d.text((M + 40, yy), ln, font=fo, fill=CREAM if dark else NAVY)
            yy += int(fo.size * 1.36)
        y += h + int(30 * k)
    return y


def s_steps(s, d, k, dark):
    y = title(d, 200, s["title"], 76 * k, dark) + 60
    for i, st in enumerate(s["steps"], 1):
        d.ellipse([M, y, M + 80, y + 80], fill=TEAL)
        n = str(i)
        fn = F(SERIF, 50)
        d.text((M + 40 - d.textlength(n, font=fn) / 2, y + 4), n, font=fn, fill=(255, 255, 255))
        d.text((M + 110, y + 6), st["head"], font=I("SemiBold", 42 * k), fill=CREAM if dark else NAVY)
        y = para(d, M + 110, y + int(64 * k), st["body"], I("Regular", 35 * k), PALE if dark else SOFT, W - 2 * M - 110, 1.35) + int(46 * k)
    return y


def s_offer(s, d, k, dark):
    y = title(d, 200, s["title"], 80 * k, dark)
    d.rounded_rectangle([M, y + 50, W - M, y + 330], radius=26, fill=TEAL)
    d.text((M + 50, y + 85), s.get("big_label", "").upper(), font=I("SemiBold", 30), fill=(220, 238, 236))
    big, bx = s["big"], M + 50
    if big.startswith("₹"):  # the serif font has no rupee sign; draw it in Inter
        fr = I("Bold", 120)
        d.text((bx, y + 152), "₹", font=fr, fill=(255, 255, 255))
        bx += d.textlength("₹", font=fr) + 6
        big = big[1:]
    d.text((bx, y + 118), big, font=F(SERIF, 140), fill=(255, 255, 255))
    y += 390
    for r in s.get("rows", []):
        d.text((M, y + 4), r["big"], font=I("Bold", 54 * k), fill=GOLD)
        para(d, M + 320, y + 20, r["small"], I("Regular", 34 * k), (220, 226, 236) if dark else SOFT, W - 2 * M - 320)
        y += int(100 * k)
    return y


def s_cta(s, d, k, dark):
    y = title(d, 230, s["title"], 92 * k, dark) + 60
    for c in s.get("contacts", []):
        d.rounded_rectangle([M, y, W - M, y + 130], radius=20, fill=NAVY2 if dark else CARD)
        d.text((M + 40, y + 24), c["label"].upper(), font=I("SemiBold", 24), fill=GOLD)
        d.text((M + 40, y + 60), c["value"], font=I("SemiBold", 42 * k), fill=CREAM if dark else NAVY)
        y += 152
    if s.get("tagline"):
        d.text((M, y + 30), s["tagline"], font=F(SERIF_I, 46), fill=GOLD)
        y += 100
    return y


KINDS = {"cover": (s_cover, True), "list": (s_list, False), "cards": (s_cards, False),
         "steps": (s_steps, False), "offer": (s_offer, True), "cta": (s_cta, True)}


def render(slide, n, total):
    fn, dark_default = KINDS[slide["type"]]
    dark = slide.get("dark", dark_default)
    k = 1.0
    for _ in range(8):  # shrink text until it clears the footer
        im, d = frame(n, total, slide.get("kicker", ""), dark)
        bottom = fn(slide, d, k, dark)
        if bottom <= H - 150:
            return im
        k *= 0.93
    print(f"warning: slide {n} still overflows", file=sys.stderr)
    return im


def main(src, out):
    post = json.load(open(src, encoding="utf-8"))
    os.makedirs(out, exist_ok=True)
    slides = post["slides"]
    ims = []
    for i, s in enumerate(slides, 1):
        im = render(s, i, len(slides))
        im.save(os.path.join(out, f"{i:02d}.jpg"), quality=92)
        ims.append(im)
    cols = 4
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 360, rows * 450), (255, 255, 255))
    for i, im in enumerate(ims):
        sheet.paste(im.resize((360, 450)), ((i % cols) * 360, (i // cols) * 450))
    sheet.save(os.path.join(out, "contact.jpg"), quality=85)
    print(f"rendered {len(ims)} slides to {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

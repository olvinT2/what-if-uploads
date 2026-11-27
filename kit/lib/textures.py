"""Procedural 2D textures for in-world screens and posters (PIL).
Fictional UI only - no real brands."""
from PIL import Image, ImageDraw, ImageFont
import os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "fonts")
TEX = os.path.join(ROOT, "assets", "textures")
os.makedirs(TEX, exist_ok=True)


def font(name, size, weight=None):
    f = ImageFont.truetype(os.path.join(FONTS, name), size)
    if weight is not None:
        try:
            f.set_variation_by_axes([weight] if name != "Inter.ttf" else [14, weight])
        except Exception:
            pass
    return f


def wallet_screen(balance="$43.00", change="+0.00%", path=None, w=800, h=520):
    """Dark, minimal fictional wallet UI ('FROGDEX')."""
    im = Image.new("RGB", (w, h), (18, 22, 30))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 56], fill=(26, 31, 42))
    d.ellipse([20, 16, 44, 40], fill=(120, 214, 140))
    d.text((56, 14), "FROGDEX", font=font("Inter.ttf", 26, 700), fill=(235, 238, 245))
    d.rounded_rectangle([w - 190, 12, w - 20, 44], 14, fill=(48, 56, 74))
    d.text((w - 172, 15), "wallet · SOL", font=font("Inter.ttf", 20, 500), fill=(190, 198, 215))
    d.text((40, 90), "TOTAL BALANCE", font=font("Inter.ttf", 22, 600), fill=(130, 140, 160))
    d.text((36, 118), balance, font=font("Inter.ttf", 96, 800), fill=(245, 247, 250))
    d.text((40, 236), change, font=font("Inter.ttf", 26, 600), fill=(150, 160, 175))
    # flat chart
    pts = [(40 + i * 18, 400 + 6 * math.sin(i * 0.9) + (i % 3) * 2) for i in range(40)]
    d.line(pts, fill=(120, 214, 140), width=4)
    d.line([(40, 450), (w - 40, 450)], fill=(40, 46, 60), width=2)
    d.rounded_rectangle([w - 230, 300, w - 40, 360], 18, fill=(120, 214, 140))
    d.text((w - 186, 312), "BUY", font=font("Inter.ttf", 30, 800), fill=(18, 22, 30))
    path = path or os.path.join(TEX, "screen_wallet_43.png")
    im.save(path)
    return path


def poster_moon(path=None, w=420, h=600):
    im = Image.new("RGB", (w, h), (36, 40, 72))
    d = ImageDraw.Draw(im)
    for i in range(60):
        x, y = (i * 97) % w, (i * 53) % (h - 200)
        d.ellipse([x, y, x + 3, y + 3], fill=(230, 230, 255))
    d.ellipse([w - 170, 40, w - 40, 170], fill=(244, 232, 196))
    # rocket
    cx, cy = 150, 360
    d.polygon([(cx, cy - 110), (cx + 34, cy - 40), (cx + 34, cy + 40), (cx - 34, cy + 40), (cx - 34, cy - 40)], fill=(240, 240, 245))
    d.polygon([(cx - 34, cy + 10), (cx - 64, cy + 60), (cx - 34, cy + 40)], fill=(232, 110, 100))
    d.polygon([(cx + 34, cy + 10), (cx + 64, cy + 60), (cx + 34, cy + 40)], fill=(232, 110, 100))
    d.ellipse([cx - 14, cy - 50, cx + 14, cy - 22], fill=(110, 170, 230))
    d.polygon([(cx - 20, cy + 40), (cx + 20, cy + 40), (cx, cy + 100)], fill=(255, 190, 90))
    d.text((34, 500), "TO THE MOON", font=font("PlayfairDisplay.ttf", 46, 800), fill=(244, 232, 196))
    path = path or os.path.join(TEX, "poster_moon.png")
    im.save(path)
    return path


def poster_chart(path=None, w=420, h=320):
    im = Image.new("RGB", (w, h), (242, 236, 226))
    d = ImageDraw.Draw(im)
    pts = [(30, 260), (90, 230), (140, 245), (200, 170), (250, 190), (310, 100), (390, 40)]
    d.line(pts, fill=(60, 160, 100), width=10, joint="curve")
    d.text((30, 20), "HODL", font=font("PlayfairDisplay.ttf", 64, 900), fill=(40, 44, 60))
    path = path or os.path.join(TEX, "poster_chart.png")
    im.save(path)
    return path


if __name__ == "__main__":
    print(wallet_screen(), poster_moon(), poster_chart())

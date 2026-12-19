"""The shelf cut into small pictures, one per group of books, cut in the black gaps between books,
so each picture stays small and sharp. Plus the title as a picture, so it can be tinier than iOS text allows."""
import sys, json, math
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/home/claude/shelf3")
import flat as F

SC = 4
GAP = 1.0
BLEED = 0.14
LEAN_AT = 3
LEAN = 7
TOP = 10            # pt free over the tallest book
GROUPS = 4          # pictures for the books in each size (iOS takes 8 pictures at most)
FAMILIES = {"small": (162, 162), "medium": (342, 162), "large": (342, 358), "extraLarge": (342, 554), "extraWide": (742, 358)}
OUT = "/home/claude/shelf3/out3/"

def q(img): return img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)

books = [b() for b in F.BOOKS]
TALL = max(hh for _, _, hh in books)
spec = {}
for fam, (W, H) in FAMILIES.items():
    area = H - TOP
    k = area * (1 + BLEED) / TALL
    lean_x = lambda k: TALL * k * math.sin(math.radians(LEAN))
    width = lambda k: sum(t for _, t, _ in books) * k + GAP * (len(books) - 1) + lean_x(k)
    if width(k) > W - 24: k *= (W - 24) / width(k)
    base = area + TALL * k * BLEED
    total = width(k)
    img = Image.new("RGBA", (math.ceil(total * SC) + 8, area * SC), (0, 0, 0, 0))
    x, edges = 0.0, [0.0]
    for i, (art, t, hh) in enumerate(books):
        bw, bh = t * k, hh * k
        if i == LEAN_AT:
            big = art.resize((round(bw * SC * 4), round(bh * SC * 4)), Image.LANCZOS)
            pad = Image.new("RGBA", (big.width + 16, big.height + 16), (0, 0, 0, 0)); pad.paste(big, (8, 8))
            r = pad.rotate(-LEAN, resample=Image.BICUBIC, expand=True)
            r = r.resize((round(r.width / 4), round(r.height / 4)), Image.LANCZOS)
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); layer.paste(r, (round(x * SC), round(base * SC) - r.height), r)
            x += bw + bh * math.sin(math.radians(LEAN)) + GAP
        else:
            sp = art.resize((round(bw * SC), round(bh * SC)), Image.LANCZOS)
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0)); layer.paste(sp, (round(x * SC), round((base - bh) * SC)), sp)
            x += bw + GAP
        img = Image.alpha_composite(img, layer)
        edges.append(x - GAP / 2)        # the middle of the gap after this book
    edges[-1] = total
    # cut into GROUPS pieces at gaps, as even as can be
    n = len(books); cuts = [0] + [round(n * g / GROUPS) for g in range(1, GROUPS)] + [n]
    pieces = []
    for g in range(GROUPS):
        a, b = edges[cuts[g]], edges[cuts[g + 1]]
        a_px, b_px = round(a * SC), round(b * SC)
        piece = img.crop((a_px, 0, b_px, area * SC))
        name = f"{fam}-{g + 1}.png"; q(piece).save(OUT + name, optimize=True)
        pieces.append({"file": name, "w": round((b_px - a_px) / SC, 2)})
    spec[fam] = {"h": area, "pieces": pieces}

print(json.dumps(spec))

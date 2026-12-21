"""Exports the whole shelf in one go, and with --push commits and pushes it.

For each widget size and each book that may lean (every book but the first), it draws the shelf with that
book leaning and cuts it in the black gaps into 4 small pictures (iOS keeps them sharp).
A middle book leans right, onto its right neighbour; the last book leans left, onto the one before it.
The scale is the same whichever book leans, so the shelf never changes size from day to day.
It writes vN/ (the pictures) and shelf.json at the root, which the widget reads: a new book needs no widget update.

    python3 export4.py          # writes vN+1/ and shelf.json
    python3 export4.py --push   # and commits and pushes them to shelf-widget
"""
import sys, os, json, math, re, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/home/claude/fonts"
PKGS = ["eb-garamond", "tenor-sans", "cutive-mono", "courier-prime", "jost", "bodoni-moda", "barlow", "ibm-plex-mono", "bevan", "ultra"]
if not os.path.isdir(FONTS + "/node_modules/@fontsource/ultra"):
    os.makedirs(FONTS, exist_ok=True)
    subprocess.run(["npm", "i", "--silent", "--prefix", FONTS] + ["@fontsource/" + p for p in PKGS], check=True)
sys.path.insert(0, HERE)
import flat as F

SC = 4              # pixels per point
GAP = 1.0           # pt between books
BLEED = 0.14        # share of the tallest book cut off by the bottom edge
LEAN = 7            # degrees
TOP = 10            # pt free over the tallest book
GROUPS = 4          # pictures per shelf (iOS takes 8 at most)
FAMILIES = {"small": (162, 162), "medium": (342, 162), "large": (342, 358), "extraLarge": (342, 554), "extraWide": (742, 358)}
RAW = "https://raw.githubusercontent.com/matheusnepo/matheusnepo.github.io/shelf-widget/"

def q(img): return img.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)

names = re.findall(r"^def (\w+)\(\):", open(os.path.join(HERE, "flat.py")).read(), re.M)
books = [b() for b in F.BOOKS]
n = len(books)
TALL = max(hh for _, _, hh in books)
LEANERS = list(range(1, n))          # all but the first

done = [int(d[1:]) for d in os.listdir(HERE) if re.fullmatch(r"v\d+", d)]
VERSION = "v%d" % (max(done + [0]) + 1)
OUT = os.path.join(HERE, VERSION); os.makedirs(OUT)

def shelf(fam, W, H, lean_at):
    area = H - TOP
    k = area * (1 + BLEED) / TALL
    # widest case: the tallest book leaning, so every day has the same scale
    width = lambda k: sum(t for _, t, _ in books) * k + GAP * (n - 1) + TALL * k * math.sin(math.radians(LEAN))
    if width(k) > W - 24: k *= (W - 24) / width(k)
    base = area + TALL * k * BLEED
    ti, hi = books[lean_at][1], books[lean_at][2]
    total = sum(t for _, t, _ in books) * k + GAP * (n - 1) + hi * k * math.sin(math.radians(LEAN))
    img = Image.new("RGBA", (math.ceil(total * SC) + 8, area * SC), (0, 0, 0, 0))
    x, edges = 0.0, [0.0]
    for i, (art, t, hh) in enumerate(books):
        bw, bh = t * k, hh * k
        if i == lean_at:
            big = art.resize((round(bw * SC * 2), round(bh * SC * 2)), Image.LANCZOS)
            pad = Image.new("RGBA", (big.width + 8, big.height + 8), (0, 0, 0, 0)); pad.paste(big, (4, 4))
            # right lean is clockwise; the last book turns the other way
            r = pad.rotate(LEAN if i == n - 1 else -LEAN, resample=Image.BICUBIC, expand=True)
            r = r.resize((round(r.width / 2), round(r.height / 2)), Image.LANCZOS)
            y = round(base * SC) - r.height
            img.alpha_composite(r, (round(x * SC), max(0, y)), (0, max(0, -y)))
            x += bw + bh * math.sin(math.radians(LEAN)) + GAP
        else:
            sp = art.resize((round(bw * SC), round(bh * SC)), Image.LANCZOS)
            y = round((base - bh) * SC)
            img.alpha_composite(sp, (round(x * SC), max(0, y)), (0, max(0, -y)))
            x += bw + GAP
        edges.append(x - GAP / 2)
    edges[-1] = total
    cuts = [0] + [round(n * g / GROUPS) for g in range(1, GROUPS)] + [n]
    pieces = []
    for g in range(GROUPS):
        a, b = round(edges[cuts[g]] * SC), round(edges[cuts[g + 1]] * SC)
        name = "%s-%d-%d.png" % (fam, lean_at, g + 1)
        q(img.crop((a, 0, b, area * SC))).save(os.path.join(OUT, name))
        pieces.append([name, round((b - a) / SC, 2)])
    return area, pieces

spec = {"version": VERSION, "base": RAW + VERSION + "/", "books": [], "leaners": LEANERS, "families": {}}
for fam, (W, H) in FAMILIES.items():
    fam_spec = {"lean": {}}
    for li in LEANERS:
        area, pieces = shelf(fam, W, H, li)
        fam_spec["h"] = area; fam_spec["lean"][str(li)] = pieces
    spec["families"][fam] = fam_spec

# book titles for VoiceOver, from the TITLES dict in flat.py, else from the function name
titles = getattr(F, "TITLES", {})
spec["books"] = [titles.get(b.__name__, b.__name__.replace("_", " ").title()) for b in F.BOOKS]
json.dump(spec, open(os.path.join(HERE, "shelf.json"), "w"), separators=(",", ":"))
print("wrote", VERSION, "with", n, "books;", len(LEANERS), "lean variants x", len(FAMILIES), "sizes")

if "--push" in sys.argv:
    g = lambda *a: subprocess.run(["git", "-C", HERE] + list(a), check=True)
    g("add", "-A")
    g("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-qm", "Shelf " + VERSION + ": " + spec["books"][-1])
    g("-c", "push.negotiate=true", "push", "-q", "origin", "shelf-widget")
    print("pushed; the widget picks it up at its next refresh")

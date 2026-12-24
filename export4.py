"""Exports the whole shelf in one go, and with --push commits and pushes it.

For each widget size and each book that may lean (every book but the first), it draws the shelf with that
book leaning and cuts it in the black gaps into 4 small pictures (iOS keeps them sharp).
A middle book leans right, onto its right neighbour; the last book leans left, onto the one before it.
The books never change size: the scale of each widget size is fixed (scale()). Each size shows the newest books
that fit in its width, whichever of them leans; when a new book does not fit, the oldest ones (left) drop out.
It writes vN/ (the pictures) and shelf.json at the root, which the widget reads: a new book needs no widget update.

    python3 export4.py          # writes vN+1/ and shelf.json
    python3 export4.py --push   # and commits and pushes them to shelf-widget
"""
import sys, os, json, math, re, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = "/home/claude/fonts"
PKGS = ["eb-garamond", "tenor-sans", "cutive-mono", "courier-prime", "jost", "bodoni-moda", "barlow", "ibm-plex-mono", "bevan", "ultra", "libre-bodoni", "barlow-condensed"]
if not all(os.path.isdir(FONTS + "/node_modules/@fontsource/" + p) for p in PKGS):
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
LEANERS = list(range(1, n))          # all but the first

done = [int(d[1:]) for d in os.listdir(HERE) if re.fullmatch(r"v\d+", d)]
VERSION = "v%d" % (max(done + [0]) + 1)
OUT = os.path.join(HERE, VERSION); os.makedirs(OUT)

# The fixed scale: that of the shelf of v13 (11 books, 198 mm thick in all, the tallest 242 mm). Do not recompute
# it from the books: a new book must not make the others smaller.
REF_N, REF_THICK, REF_TALL = 11, 198, 242
SIN, COS, TAN = (fn(math.radians(LEAN)) for fn in (math.sin, math.cos, math.tan))
SIDE = 12           # pt free at each side, at least

def scale(W, H):
    """pt per mm"""
    return min((H - TOP) * (1 + BLEED) / REF_TALL, (W - 2 * SIDE - GAP * (REF_N - 1)) / (REF_THICK + REF_TALL * SIN))

def newest(W, H):
    """Index of the oldest book shown: as many of the newest as fit, with room for the tallest of them to lean."""
    k, first = scale(W, H), n - 1
    for i in range(n - 1, -1, -1):
        part = books[i:]
        if sum(t for _, t, _ in part) * k + GAP * (len(part) - 1) + max(hh for _, _, hh in part) * k * SIN > W - 2 * SIDE: break
        first = i
    return first

def order(L):
    """The order in which the widget goes through a list of leaners, day by day (leanOf in widget.js)."""
    m, step = len(L), 3
    while m > 1 and math.gcd(step, m) != 1: step += 1
    return [L[j * step % m] for j in range(m)]

def lean_map(first):
    """The widget picks 1 leaner a day for all sizes. Where that book is not shown, or is the first one shown, a
    visible one leans. Goes through all the visible ones in turn, never the same one 2 days running."""
    days, vis = order(LEANERS), order(list(range(first + 1, n)) or [first])
    out = [vis[j % len(vis)] for j in range(len(days))]
    if len(vis) > 2 and out[-1] == out[0]: out[-1] = vis[1]
    return dict(zip(days, out))

def place(shown, lean_at, k):
    """Where each book stands, in pt: left edges, the corner the leaning book stands on, and the total width.
    The leaning book rests on what is really there: its top corner on a taller neighbour, or its side on the
    top corner of a shorter one, hanging over it. The same GAP as between all books stays free there, so they never merge."""
    xs, x, lean_x = {}, 0.0, None
    for j, (i, (_, t, hh)) in enumerate(shown):
        bw, bh = t * k, hh * k
        if i != lean_at:
            xs[i] = x; x += bw + GAP; continue
        xs[i] = x
        # how far the side is from the foot, at that height, and the gap (measured square to the side)
        reach = lambda other: min(other * k, bh * COS) * TAN + GAP / COS
        if i == n - 1:       # leans left, onto the ones before it
            lean_x = max([x] + [xs[p] + tp * k + reach(hp) for p, (_, tp, hp) in shown[:j]])
            x = lean_x + bw * COS + GAP
        else:                # leans right, onto the ones after it
            lean_x, off, nx = x + bw * COS, 0.0, 0.0
            for _, (_, tp, hp) in shown[j + 1:]:
                nx = max(nx, lean_x + reach(hp) - off); off += tp * k + GAP
            x = nx
    total = x - GAP
    if lean_at != n - 1: total = max(total, lean_x + books[lean_at][2] * k * SIN)
    return xs, lean_x, total

def shelf(fam, W, H, first, lean_at):
    area, k = H - TOP, scale(W, H)
    shown = list(enumerate(books))[first:]; m = len(shown)
    base = max(area + REF_TALL * k * BLEED, max(hh for _, (_, _, hh) in shown) * k)
    xs, lean_x, total = place(shown, lean_at, k)
    img = Image.new("RGBA", (math.ceil(total * SC) + 8, area * SC), (0, 0, 0, 0))
    for i, (art, t, hh) in shown:
        bw, bh = t * k, hh * k
        if i == lean_at:
            big = art.resize((round(bw * SC * 2), round(bh * SC * 2)), Image.LANCZOS)
            pad = Image.new("RGBA", (big.width + 8, big.height + 8), (0, 0, 0, 0)); pad.paste(big, (4, 4))
            left = i == n - 1        # the last book turns the other way
            r = pad.rotate(LEAN if left else -LEAN, resample=Image.BICUBIC, expand=True)
            r = r.resize((round(r.width / 2), round(r.height / 2)), Image.LANCZOS)
            # it stands on its bottom corner on the side it leans to: lean_x is that corner
            cx = lean_x + (bw * COS - bh * SIN) / 2 * (1 if left else -1)
            cy = base - (bh * COS + bw * SIN) / 2
            px, y = round(cx * SC - r.width / 2), round(cy * SC - r.height / 2)
            img.alpha_composite(r, (max(0, px), max(0, y)), (max(0, -px), max(0, -y)))
        else:
            sp = art.resize((round(bw * SC), round(bh * SC)), Image.LANCZOS)
            y = round((base - bh) * SC)
            img.alpha_composite(sp, (round(xs[i] * SC), max(0, y)), (0, max(0, -y)))
    # cut in the gaps, but never where the leaning book touches its neighbour: it may hang over it there
    edges = [0.0] + [xs[i] - GAP / 2 for i, _ in shown[1:]] + [total]
    touch = (lean_at if lean_at == n - 1 else lean_at + 1) - first
    cuts = [0] + [round(m * g / GROUPS) for g in range(1, GROUPS)] + [m]
    if touch in cuts[1:-1]:
        g = cuts.index(touch)
        free = [c for c in (touch - 1, touch + 1) if cuts[g - 1] < c < cuts[g + 1]]
        cuts[g] = free[0] if free else cuts[g - 1]
    pieces = []
    for g in range(GROUPS):
        if cuts[g] == cuts[g + 1]: continue
        a, b = round(edges[cuts[g]] * SC), round(edges[cuts[g + 1]] * SC)
        name = "%s-%d-%d.png" % (fam, lean_at, g + 1)
        q(img.crop((a, 0, b, area * SC))).save(os.path.join(OUT, name))
        pieces.append([name, round((b - a) / SC, 2)])
    return area, pieces

spec = {"version": VERSION, "base": RAW + VERSION + "/", "books": [], "leaners": LEANERS, "families": {}}
for fam, (W, H) in FAMILIES.items():
    fam_spec = {"lean": {}}
    first = newest(W, H); lm = lean_map(first); drawn = {}
    for li in LEANERS:
        at = lm[li]
        if at not in drawn: drawn[at] = shelf(fam, W, H, first, at)
        fam_spec["h"], fam_spec["lean"][str(li)] = drawn[at]
    print(fam, "shows", n - first, "of", n, "books")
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

from PIL import Image, ImageDraw, ImageFont

FS = "/home/claude/fonts/node_modules/@fontsource/"
FONT = {
    "garamond": FS + "eb-garamond/files/eb-garamond-latin-400-normal.woff",
    "garamond5": FS + "eb-garamond/files/eb-garamond-latin-500-normal.woff",
    "helv_b": "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "helv": "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "optima": FS + "tenor-sans/files/tenor-sans-latin-400-normal.woff",
    "typewriter": FS + "cutive-mono/files/cutive-mono-latin-400-normal.woff",
}
PX = 16  # px per mm
# Rule: a spine that is white in the photo is drawn slightly off-white, so it never merges with the white ground.
OFFWHITE = (234, 231, 224, 255)

def f(name, px): return ImageFont.truetype(FONT[name], max(1, int(px)))

def run(img, text, font, color, y0, y1=None, size_mm=None, x=0.5, squeeze=1.0, track=0.0, bold=0):
    """Text along the spine, top to bottom, fitted between y0..y1 (shares of height) or at size_mm."""
    W, H = img.size
    size = (size_mm or 10) * PX
    fo = f(font, size)
    L = fo.getlength(text) * squeeze + track * PX * len(text)
    if y1 is not None:
        k = (y1 - y0) * H / L; size *= k; track *= k; fo = f(font, size)
    asc, desc = fo.getmetrics()
    w = int(fo.getlength(text) + track * PX * len(text)) + 8
    t = Image.new("RGBA", (w, asc + desc), (0, 0, 0, 0)); d = ImageDraw.Draw(t); cx = 0
    for ch in text:
        d.text((cx, 0), ch, font=fo, fill=color, stroke_width=int(bold * size), stroke_fill=color); cx += fo.getlength(ch) + track * PX
    if squeeze != 1.0: t = t.resize((max(1, int(t.width * squeeze)), t.height), Image.LANCZOS)
    t = t.rotate(-90, expand=True)
    # centre the x-height band, not the whole box, on the spine axis
    bbox = t.getbbox() or (0, 0, t.width, t.height)
    ink_mid = (bbox[0] + bbox[2]) / 2
    img.alpha_composite(t, (int(W * x - ink_mid), int(y0 * H)))

def flat_text(img, text, font, color, cx, y, px, anchor="mt"):
    ImageDraw.Draw(img).text((cx, y), text, font=f(font, px), fill=color, anchor=anchor)

# ---------------- spines, from Mat's photos. mm: thickness, height (sources: retailer listings)
def will_to_change():
    t, h = 15, 210; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), (238, 160, 87, 255))
    run(im, "bell hooks", "garamond", (252, 244, 232, 255), 0.164, 0.418)
    run(im, "the will to change", "garamond5", bold=0.01, color=None) if False else run(im, "the will to change", "garamond5", (238, 78, 92, 255), 0.484, 0.813)
    ink = (92, 54, 22, 255); d = ImageDraw.Draw(im)
    # Washington Square Press arch with W S P
    cx, top, aw, ah = W / 2, 0.905 * H, 0.42 * W, 0.042 * H
    d.rounded_rectangle([cx - aw / 2, top, cx + aw / 2, top + ah], radius=aw / 2, outline=ink, width=max(2, PX // 6))
    d.rectangle([cx - aw / 2 + 2, top + ah - aw / 2, cx + aw / 2 - 2, top + ah], fill=(238, 160, 87, 255))
    d.line([cx - aw / 2, top + aw / 2, cx - aw / 2, top + ah], fill=ink, width=max(2, PX // 6))
    d.line([cx + aw / 2, top + aw / 2, cx + aw / 2, top + ah], fill=ink, width=max(2, PX // 6))
    d.line([cx - aw / 2, top + ah, cx + aw / 2, top + ah], fill=ink, width=max(2, PX // 6))
    for ch, dx, dy in (("W", -0.17, 0.30), ("S", 0.0, 0.52), ("P", 0.17, 0.74)):
        flat_text(im, ch, "garamond", ink, cx + dx * aw, top + dy * ah, aw * 0.42, "mm")
    flat_text(im, "WASHINGTON", "garamond5", ink, cx, top + ah + 0.006 * H, W * 0.1)
    flat_text(im, "SQUARE PRESS", "garamond5", ink, cx, top + ah + 0.013 * H, W * 0.1)
    d.line([cx - aw * 0.55, top + ah + 0.022 * H, cx + aw * 0.55, top + ah + 0.022 * H], fill=ink, width=max(1, PX // 10))
    flat_text(im, "ATRIA", "garamond5", ink, cx, top + ah + 0.025 * H, W * 0.09)
    return im, t, h

def among_the_thugs():
    t, h = 18, 203; W, H = t * PX, h * PX
    bg = (38, 35, 34, 255); im = Image.new("RGBA", (W, H), bg)
    run(im, "Among the Thugs", "helv_b", (244, 238, 186, 255), 0.034, 0.507)
    run(im, "Bill Buford", "helv_b", (248, 245, 236, 255), 0.536, 0.793)
    run(im, "Vintage", "helv_b", (244, 232, 196, 255), 0.84, 0.88)
    # Vintage mark: a slim white diagonal arrow
    d = ImageDraw.Draw(im); cx, cy, s = W / 2, 0.945 * H, W * 0.24
    d.polygon([(cx + s * 0.9, cy - s * 1.1), (cx - s * 0.35, cy + s * 0.25), (cx - s * 0.9, cy + s * 1.1), (cx + s * 0.3, cy - s * 0.1)], fill=(244, 240, 230, 255))
    return im, t, h

def colossus_of_maroussi():
    t, h = 21, 172; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), (232, 210, 170, 255)); ink = (43, 35, 27, 255)
    run(im, "NONFIC", "helv", ink, 0.026, 0.078, x=0.36)
    run(im, "THE COLOSSUS OF MAROUSSI", "optima", ink, 0.114, 0.588, squeeze=0.80, bold=0.035)
    run(im, "Henry Miller", "optima", ink, 0.597, 0.728, squeeze=0.86, bold=0.035)
    run(im, "671-78889-2-195", "helv", ink, 0.752, 0.868, x=0.56)
    # Pocket Books kangaroo, simplified, and the imprint
    d = ImageDraw.Draw(im); cx, cy, s = W / 2, 0.92 * H, W * 0.09
    d.ellipse([cx - s * 0.7, cy - s * 0.3, cx + s * 0.5, cy + s * 0.9], fill=ink)          # body
    d.ellipse([cx + s * 0.2, cy - s * 1.0, cx + s * 0.75, cy - s * 0.45], fill=ink)        # head
    d.polygon([(cx + s * 0.5, cy - s * 1.0), (cx + s * 0.6, cy - s * 1.45), (cx + s * 0.7, cy - s * 0.95)], fill=ink)   # ear
    d.polygon([(cx - s * 0.6, cy + s * 0.6), (cx - s * 1.6, cy + s * 1.3), (cx - s * 0.4, cy + s * 0.9)], fill=ink)     # tail
    d.polygon([(cx, cy + s * 0.8), (cx + s * 0.9, cy + s * 1.2), (cx + s * 0.1, cy + s * 1.15)], fill=ink)              # foot
    flat_text(im, "POCKET", "helv_b", ink, cx, 0.955 * H, W * 0.13)
    flat_text(im, "BOOKS", "helv_b", ink, cx, 0.966 * H, W * 0.13)
    return im, t, h

BOOKS = [will_to_change, among_the_thugs, colossus_of_maroussi]

FONT.update({
    "courier_b": FS + "courier-prime/files/courier-prime-latin-700-normal.woff",
    "courier": FS + "courier-prime/files/courier-prime-latin-400-normal.woff",
    "jost6": FS + "jost/files/jost-latin-600-normal.woff",
    "jost7": FS + "jost/files/jost-latin-700-normal.woff",
    "bodoni7": FS + "bodoni-moda/files/bodoni-moda-latin-700-normal.woff",
    "bodoni6": FS + "bodoni-moda/files/bodoni-moda-latin-600-normal.woff",
    "barlow5": FS + "barlow/files/barlow-latin-500-normal.woff",
    "gill": "/usr/share/fonts/truetype/adf/GilliusADF-Regular.otf",
    "gill_b": "/usr/share/fonts/truetype/adf/GilliusADF-Bold.otf",
    "inter": "/usr/share/fonts/opentype/inter/Inter-Regular.otf",
})

def vintage_sun(d, cx, cy, r, ink):
    """Vintage's mark: a sun on lines, with a small point under it."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r * 0.2], fill=ink)
    lw = max(1, int(r * 0.12))
    for i, w in enumerate((1.0, 0.8, 0.55)):
        y = cy + r * (0.42 + i * 0.28); d.line([cx - r * w, y, cx + r * w, y], fill=ink, width=lw)
    d.polygon([(cx - r * 0.25, cy + r * 1.3), (cx + r * 0.25, cy + r * 1.3), (cx, cy + r * 1.65)], fill=ink)

def open_city():
    t, h = 17, 203; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), (246, 201, 58, 255))
    run(im, "OPEN CITY", "courier_b", (233, 80, 58, 255), 0.14, 0.497, bold=0.02)
    ink = (47, 58, 42, 255)
    run(im, "TEJU", "courier", ink, 0.57, 0.708, x=0.69, track=4.5)
    run(im, "COLE", "courier", ink, 0.57, 0.708, x=0.33, track=4.5)
    d = ImageDraw.Draw(im); cx, cy, r = W / 2, 0.911 * H, W * 0.2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(26, 26, 22, 255))
    hw = r * 0.55; yb = cy + r * 0.4; c = (246, 201, 58, 255)
    d.rectangle([cx - hw, cy - r * 0.05, cx + hw, yb], fill=c)
    d.polygon([(cx - hw * 1.15, cy - r * 0.05), (cx, cy - r * 0.55), (cx + hw * 1.15, cy - r * 0.05)], fill=c)
    flat_text(im, "RANDOM", "helv", (26, 26, 22, 255), cx, 0.937 * H, W * 0.11)
    flat_text(im, "HOUSE", "helv", (26, 26, 22, 255), cx, 0.948 * H, W * 0.11)
    return im, t, h

def design_as_art():
    t, h = 14, 198; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), OFFWHITE)
    run(im, "Design as Art.  Bruno Munari", "helv", (34, 34, 34, 255), 0.048, 0.51)
    d = ImageDraw.Draw(im); cx, cy, rx, ry = W / 2, 0.933 * H, W * 0.19, W * 0.27
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(232, 116, 59, 255))
    d.ellipse([cx - rx * 0.72, cy - ry * 0.78, cx + rx * 0.72, cy + ry * 0.78], fill=(250, 250, 248, 255))
    d.ellipse([cx - rx * 0.42, cy - ry * 0.62, cx + rx * 0.42, cy + ry * 0.6], fill=(20, 20, 20, 255))      # penguin body
    d.ellipse([cx - rx * 0.22, cy - ry * 0.25, cx + rx * 0.22, cy + ry * 0.5], fill=(250, 250, 248, 255))   # belly
    return im, t, h

def breakfast_at_tiffanys():
    t, h = 11, 198; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), OFFWHITE); d = ImageDraw.Draw(im)
    pts = [(0, 0.79 * H)]
    import random; rnd = random.Random(4)
    for i in range(1, 9): pts.append((W * i / 8, H * (0.79 - 0.05 * i / 8 + rnd.uniform(-0.006, 0.006))))
    d.polygon(pts + [(W, H), (0, H)], fill=(168, 213, 198, 255))
    run(im, "Truman Capote", "jost6", (93, 184, 221, 255), 0.066, 0.33)
    run(im, "Breakfast at Tiffany\u2019s", "jost7", (34, 36, 40, 255), 0.35, 0.69)
    vintage_sun(d, W / 2, 0.858 * H, W * 0.16, (20, 20, 20, 255))
    run(im, "VINTAGE", "helv_b", (20, 20, 20, 255), 0.89, 0.94)
    return im, t, h

def chronicles():
    t, h = 21, 214; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), (30, 28, 28, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 0.354 * H], fill=OFFWHITE)
    run(im, "BOB DYLAN", "bodoni7", (24, 22, 22, 255), 0.024, 0.32, track=0.5)
    run(im, "CHRONICLES", "bodoni7", (244, 242, 238, 255), 0.366, 0.69, squeeze=0.72)
    run(im, "VOLUME ONE", "bodoni6", (244, 242, 238, 255), 0.695, 0.858, squeeze=0.8)
    cx, cy, s = W / 2, 0.932 * H, W * 0.17
    d.rectangle([cx - s, cy - s * 1.1, cx + s, cy + s * 1.1], fill=(200, 50, 60, 255))
    d.line([cx - s * 0.5, cy + s * 0.8, cx + s * 0.1, cy - s * 0.2, cx + s * 0.55, cy - s * 0.75], fill=(30, 28, 28, 255), width=max(2, int(s * 0.25)))
    flat_text(im, "SIMON & SCHUSTER", "garamond5", (200, 50, 60, 255), cx, 0.959 * H, W * 0.075)
    flat_text(im, "PAPERBACKS", "garamond5", (200, 50, 60, 255), cx, 0.967 * H, W * 0.075)
    return im, t, h

def the_children_act():
    t, h = 13, 198; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), (239, 216, 212, 255))
    run(im, "Ian McEwan", "gill", (62, 62, 62, 255), 0.04, 0.28)
    run(im, "The Children Act", "gill_b", (224, 51, 60, 255), 0.29, 0.58)
    run(im, "VINTAGE", "gill", (62, 62, 62, 255), 0.90, 0.976)
    return im, t, h

def giovannis_room():
    t, h = 12, 198; W, H = t * PX, h * PX
    im = Image.new("RGBA", (W, H), (244, 226, 60, 255)); ink = (40, 40, 34, 255)
    run(im, "JAMES BALDWIN \u2022 GIOVANNI\u2019S ROOM", "barlow5", ink, 0.02, 0.62, track=0.35)
    run(im, "VINTAGE", "barlow5", ink, 0.827, 0.875, track=0.3)
    vintage_sun(ImageDraw.Draw(im), W / 2, 0.905 * H, W * 0.17, ink)
    return im, t, h

BOOKS = [will_to_change, among_the_thugs, colossus_of_maroussi, open_city, design_as_art, breakfast_at_tiffanys, chronicles, the_children_act, giovannis_room]

def stoner():
    t, h = 18, 203; W, H = t * PX, h * PX
    bg = (45, 58, 102, 255); im = Image.new("RGBA", (W, H), bg)
    run(im, "STONER", "gill_b", (222, 222, 214, 255), 0.07, 0.157, x=0.37, track=0.25)
    run(im, "JOHN WILLIAMS", "gill", (217, 210, 76, 255), 0.07, 0.245, x=0.63, track=0.2)
    # NYRB mark: a yellow pill with "nyrb" in a dark serif
    d = ImageDraw.Draw(im); cx, cy, pw, ph = W / 2, 0.962 * H, 0.66 * W, 0.024 * H
    d.rounded_rectangle([cx - pw / 2, cy - ph / 2, cx + pw / 2, cy + ph / 2], radius=ph / 2, fill=(232, 208, 62, 255))
    flat_text(im, "nyrb", "garamond5", (34, 32, 30, 255), cx, cy, ph * 0.95, "mm")
    return im, t, h

BOOKS.append(stoner)

FONT.update({"plexmono": FS + "ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff"})

def infinity_machine():
    """Penguin Press hardcover: orange jacket, the title and author repeated three times
    as short mono lines across the spine, left-aligned; Penguin Press square at the foot."""
    t, h = 38, 242; W, H = t * PX, h * PX
    bg = (208, 76, 45, 255); ink = (243, 226, 208, 255)
    im = Image.new("RGBA", (W, H), bg); d = ImageDraw.Draw(im)
    fo = f("plexmono", 4.3 * PX); asc, _ = fo.getmetrics()
    capt = fo.getbbox("H")[1]; caph = fo.getbbox("H")[3] - capt
    adv = fo.getlength("M"); x0 = 0.14 * W
    # spacing so SEBASTIAN spans 0.14..0.806 of the width, as in the photo
    track = ((0.806 - 0.14) * W - fo.getlength("SEBASTIAN")) / 8
    lines = ["THE", "INFINITY", "MACHINE", "---", "SEBASTIAN", "MALLABY", "---"] * 3
    pitch, first = 8.67 / h, 17.2 / h
    for i, s in enumerate(lines):
        cy = (first + i * pitch) * H; x = x0
        for ch in s:
            d.text((x, cy - capt - caph / 2), ch, font=fo, fill=ink); x += adv + track
    # Penguin Press: an off-white square with the line-drawn P, the imprint under it
    S = 0.26 * W; sx, sy = 0.2 * W, 0.876 * H - S / 2
    p = Image.new("RGBA", (int(S), int(S)), (236, 228, 218, 255)); pd = ImageDraw.Draw(p)
    lw = max(2, int(S * 0.028)); X = lambda v: v * S
    # drawn as in the photo (book lying down), then turned upright
    pd.arc([X(.152), X(.237), X(.543), X(.711)], 180, 360, fill=bg, width=lw)
    pd.line([X(.152), X(.474), X(.152), X(.684)], fill=bg, width=lw)
    pd.line([X(.543), X(.474), X(.543), X(.684)], fill=bg, width=lw)
    pd.line([X(.152), X(.50), X(.826), X(.50)], fill=bg, width=lw)
    pd.line([X(.152), X(.684), X(.76), X(.684)], fill=bg, width=lw)
    im.alpha_composite(p.rotate(-90, expand=True), (int(sx), int(sy)))
    for k, s in enumerate(("Penguin", "Press")):
        flat_text(im, s, "helv", ink, sx, sy + S * 1.1 + k * S * 0.25, S * 0.25, "lt")
    return im, t, h

BOOKS.append(infinity_machine)

FONT.update({"bevan": FS + "bevan/files/bevan-latin-400-normal.woff", "ultra": FS + "ultra/files/ultra-latin-400-normal.woff"})

def _box_text(im, text, font, color, x0, x1, cy, cap, shear=0.0, track=0.0):
    """Lying text: capitals `cap` px tall, squeezed or widened to run from x0 to x1, centred on cy."""
    fo = f(font, cap * 2); tr = track * cap * 2
    w = sum(fo.getlength(c) + tr for c in text)
    t = Image.new("RGBA", (int(w) + 40, int(cap * 5)), color[:3] + (0,)); d = ImageDraw.Draw(t); x = 20
    for c in text: d.text((x, cap), c, font=fo, fill=color); x += fo.getlength(c) + tr
    if shear:
        t = t.transform((int(t.width + shear * t.height), t.height), Image.AFFINE, (1, shear, -shear * t.height, 0, 1, 0), Image.BICUBIC)
    t = t.crop(t.getbbox()).resize((round(x1 - x0), round(cap)), Image.LANCZOS)
    im.alpha_composite(t, (round(x0), round(cy - cap / 2)))

def underground_railroad():
    """Doubleday hardcover: red jacket, mint railway tracks that cross the spine, dark condensed Clarendon capitals.
    Drawn lying down, as in the photo (head at the left), then turned upright."""
    import math
    t, h = 28, 241; W, H = h * PX, t * PX
    red, mint, ink = (233, 88, 82, 255), (208, 236, 220, 255), (40, 40, 22, 255)
    im = Image.new("RGBA", (W, H), red); d = ImageDraw.Draw(im)
    X = lambda v: v * W                 # share of the length
    Y = lambda mm: mm * PX              # mm from the front-cover edge
    def curve(p0, c, p1, n=24):
        return [tuple((1 - s) ** 2 * a + 2 * s * (1 - s) * b + s * s * e for a, b, e in zip(p0, c, p1)) for s in (i / n for i in range(n + 1))]
    def band(pts, w):
        d.line(pts, fill=mint, width=round(w))
        for x, y in pts[1:-1]: d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=mint)
    def rails(pts, gauge=1.5, pitch=1.35, tie=2.5):
        """Two rails and evenly spaced sleepers along a polyline."""
        g, tl, lw = gauge * PX / 2, tie * PX / 2, round(0.32 * PX); left = 0.0
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            L = math.hypot(xb - xa, yb - ya)
            if not L: continue
            ux, uy = (xb - xa) / L, (yb - ya) / L; nx, ny = -uy, ux
            for s in (-g, g): d.line([xa + nx * s, ya + ny * s, xb + nx * s, yb + ny * s], fill=ink, width=lw)
            q = left
            while q < L:
                cx, cy = xa + ux * q, ya + uy * q
                d.line([cx - nx * tl, cy - ny * tl, cx + nx * tl, cy + ny * tl], fill=ink, width=round(0.5 * PX)); q += pitch * PX
            left = q - L
    bw = 5.0 * PX; y1 = Y(3.9)
    main = [(-20, y1), (X(0.385), y1)] + curve((X(0.385), y1), (X(0.425), y1), (X(0.455), Y(1.6))) + [(X(0.505), Y(-2.2))]
    # first crossing: comes from the cover, turns to the head at the back edge
    c1 = [(X(0.120), Y(-2)), (X(0.107), Y(3.0)), (X(0.107), Y(22.5))] + curve((X(0.107), Y(22.5)), (X(0.107), Y(28.6)), (X(0.080), Y(28.6))) + [(-20, Y(28.6))]
    c2 = [(X(0.570), -20), (X(0.570), H + 20)]
    foot = [(X(0.752), Y(-2))] + curve((X(0.760), Y(1.0)), (X(0.768), y1 + Y(0.4)), (X(0.790), y1 + Y(0.4))) + [(W + 20, y1 + Y(0.4))]
    spur = [(X(0.200), Y(-2)), (X(0.186), Y(2.6))]
    for p in (spur, main, c1, c2, foot): band(p, bw)
    for p in (spur, main, c1, c2, foot): rails(p)
    cy, cap = Y(15.2), 8.2 * PX
    _box_text(im, "THE", "bevan", ink, X(0.018), X(0.077), cy, cap, track=0.12)
    _box_text(im, "UNDERGROUND RAILROAD", "bevan", ink, X(0.134), X(0.545), cy, cap, track=0.12)
    _box_text(im, "COLSON  WHITEHEAD", "bevan", ink, X(0.604), X(0.933), cy, cap, track=0.12)
    _box_text(im, "DOUBLEDAY", "ultra", ink, X(0.604), X(0.733), Y(4.6), 1.9 * PX, shear=0.3, track=0.22)
    # Doubleday's anchor with the dolphin, lying with its flukes to the foot
    ax, bx, ay, lw = X(0.510), X(0.545), Y(4.4), round(0.42 * PX)
    d.line([ax, ay, bx, ay], fill=ink, width=lw)
    d.ellipse([ax - 0.7 * PX, ay - 0.7 * PX, ax + 0.7 * PX, ay + 0.7 * PX], outline=ink, width=round(0.3 * PX))
    d.line([ax + 1.5 * PX, ay - 1.1 * PX, ax + 1.5 * PX, ay + 1.1 * PX], fill=ink, width=lw)
    r = 2.1 * PX; d.arc([bx - 2 * r, ay - r, bx, ay + r], -75, 75, fill=ink, width=round(0.6 * PX))
    wave = [(ax + 2.2 * PX + i * 0.16 * PX, ay + math.sin(i / 25 * 2 * math.pi) * 0.75 * PX) for i in range(26)]
    d.line(wave, fill=ink, width=round(0.5 * PX), joint="curve")
    return im.rotate(-90, expand=True), t, h

BOOKS.append(underground_railroad)

FONT.update({"librebodoni5": FS + "libre-bodoni/files/libre-bodoni-latin-500-normal.woff"})

def foster():
    """Grove Press hardcover: white jacket, widely spaced Bodoni title, the author in a small geometric sans,
    Grove's folded-bird mark at the foot. Drawn lying down, then turned upright."""
    t, h = 18, 184; W, H = h * PX, t * PX
    im = Image.new("RGBA", (W, H), OFFWHITE)
    _box_text(im, "FOSTER", "librebodoni5", (24, 32, 34, 255), 0.096 * W, 0.354 * W, 0.49 * H, 7.8 * PX, track=0.13)
    _box_text(im, "CLAIRE KEEGAN", "jost6", (36, 54, 78, 255), 0.628 * W, 0.859 * W, 0.49 * H, 4.1 * PX, track=0.13)
    im = im.rotate(-90, expand=True); d = ImageDraw.Draw(im)
    # the mark: a post, two wings spread from its middle, thin gaps between the folds
    ink = (18, 22, 24, 255); u = 4.3 * PX / 345; cx, top = im.width * 0.5, 0.927 * im.height
    P = lambda *pts: [(cx + (x - 455) * u * 1.12, top + (y - 330) * u) for x, y in pts]
    d.polygon(P((390, 330), (520, 330), (520, 385), (405, 495), (390, 480)), fill=ink)
    d.polygon(P((262, 370), (375, 390), (375, 480), (368, 474)), fill=ink)
    d.polygon(P((645, 382), (525, 402), (420, 502), (460, 512), (520, 510), (540, 495)), fill=ink)
    d.polygon(P((390, 525), (455, 540), (520, 527), (520, 675), (390, 675)), fill=ink)
    return im, t, h

BOOKS.append(foster)

FONT.update({"barlowc7": FS + "barlow-condensed/files/barlow-condensed-latin-700-normal.woff"})

def childish_literature():
    """Penguin paperback: white spine, author and title in bold condensed green capitals, the orange Penguin
    oval between them, upright. Drawn lying down, then turned upright."""
    t, h = 13.5, 197; W, H = round(h * PX), round(t * PX)
    im = Image.new("RGBA", (W, H), OFFWHITE); green = (24, 104, 66, 255)
    _box_text(im, "ALEJANDRO ZAMBRA", "barlowc7", green, 0.036 * W, 0.423 * W, 0.49 * H, 6.4 * PX, track=0.03)
    _box_text(im, "CHILDISH LITERATURE", "barlowc7", green, 0.543 * W, 0.949 * W, 0.49 * H, 6.4 * PX, track=0.03)
    im = im.rotate(-90, expand=True)
    # the mark, drawn 4x and scaled down: orange oval, black penguin, white front
    k = 4; mw, mh = round(8.6 * PX * k), round(12.9 * PX * k)
    m = Image.new("RGBA", (mw, mh), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    P = lambda *p: [(x * mw, y * mh) for x, y in p]
    black = (24, 22, 20, 255)
    d.ellipse([0, 0, mw - 1, mh - 1], fill=(240, 92, 34, 255))
    d.ellipse(P((0.37, 0.10), (0.61, 0.29)), fill=black)                                   # head
    d.polygon(P((0.40, 0.14), (0.24, 0.205), (0.41, 0.215)), fill=black)                   # beak
    d.polygon(P((0.39, 0.22), (0.60, 0.22), (0.72, 0.38), (0.79, 0.60), (0.74, 0.64), (0.71, 0.56), (0.70, 0.76), (0.61, 0.86),
                (0.37, 0.86), (0.29, 0.76), (0.28, 0.56), (0.24, 0.63), (0.20, 0.59), (0.28, 0.38)), fill=black)     # body, flippers
    d.ellipse(P((0.32, 0.29), (0.65, 0.83)), fill=OFFWHITE)                                # front
    d.polygon(P((0.41, 0.24), (0.54, 0.24), (0.61, 0.42), (0.35, 0.42)), fill=OFFWHITE)    # throat
    m = m.resize((mw // k, mh // k), Image.LANCZOS)
    im.alpha_composite(m, (round(im.width * 0.51 - m.width / 2), round(0.483 * im.height - m.height / 2)))
    return im, t, h

BOOKS.append(childish_literature)

# Titles for VoiceOver, by spine function. A new book adds its line here.
TITLES = {"will_to_change": "The Will to Change", "among_the_thugs": "Among the Thugs", "colossus_of_maroussi": "The Colossus of Maroussi",
          "open_city": "Open City", "design_as_art": "Design as Art", "breakfast_at_tiffanys": "Breakfast at Tiffany's",
          "chronicles": "Chronicles: Volume One", "the_children_act": "The Children Act", "giovannis_room": "Giovanni's Room",
          "stoner": "Stoner", "infinity_machine": "The Infinity Machine", "underground_railroad": "The Underground Railroad",
          "foster": "Foster", "childish_literature": "Childish Literature"}

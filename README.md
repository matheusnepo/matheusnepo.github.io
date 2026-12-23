Images for Mat's 2026 bookshelf widget ("My Books", iPhone widget artifact https://claude.ai/artifact/7AnNfpDSLSxg2pyLWVJdjh). Not part of the site.

The widget reads `shelf.json` here at each refresh (about every 3 h). So adding a book only touches this repo:
do NOT open, check or republish the widget artifact.

## To add a book (for Claude, in a new chat). 3 steps, nothing else.
1. `git clone --depth 1 -b shelf-widget https://github.com/matheusnepo/matheusnepo.github.io /home/claude/matheusnepo.github.io`
2. In `flat.py`, write a new spine function from Mat's photo, after the last one: flat vector, no photo, effects,
   shadow or 3D. Match its real colors, typefaces, layout and title size. Use its real thickness × height in mm
   (one web search: a retailer listing). A white spine is always `OFFWHITE`. Then `BOOKS.append(fn)` and add its
   title to `TITLES` (at the end of the file). New font: add it to `FONT` and its @fontsource package to `PKGS`
   in `export4.py`. To compare with the photo, render it alone: `python3 -c "import flat; flat.fn()[0].save('/tmp/s.png')"`.
3. `python3 export4.py --push`. It installs the fonts if needed, draws the shelf for every size and every
   leaning book into a new `vN/`, writes `shelf.json`, commits and pushes. Done: tell Mat it shows up at the
   widget's next refresh.

## How the lean works
Each day another book leans 7° (picked by the widget at its first refresh after midnight; it draws no days ahead, since iOS downloads at most 8 pictures), in a fixed shuffle that uses every book once before repeating (never the first
book). A middle book leans right, onto its neighbour; the last book leans left, onto the one before it.
It must always touch what it leans on (`place()`): its top corner on a taller neighbour, its side on the top corner of a shorter one.
The 1 pt gap stays free there too: leaning books never merge with the neighbour.
The widget picks the day's pictures from `shelf.json`; the scale is the same every day.

## How many books show
The books never shrink: each widget size has a fixed scale (`scale()` in `export4.py`) and shows as many of the newest
books as fit in its width. Newest = last in `BOOKS`, at the right. When a new one does not fit, the oldest leave from
the left. `export4.py` does this by itself; keep every book in `BOOKS`. In a size where the day's leaning book is not
shown, a visible one leans instead.

Locked look: black ground, books centered at real proportions, 1 pt gaps, bleeding off the bottom, no title.
`export3.py` and the folders v1–v12 are older versions, kept for the widget's fallback (v12).

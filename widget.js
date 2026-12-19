// 2026 books: the spines of the books read this year, flat and at real proportions, on a black ground.
// The spines are pictures kept on GitHub (branch shelf-widget). load() reads shelf.json there, which names
// the current version folder, the books and the pictures for each size, so a new book needs no widget update.
// Each day a different book leans: a middle one to the right, onto its neighbour; the last one to the left.
const SPEC = "https://raw.githubusercontent.com/matheusnepo/matheusnepo.github.io/shelf-widget/shelf.json";
// Used only until the first load works: v12, with Open City leaning.
const FALLBACK = { base: "https://raw.githubusercontent.com/matheusnepo/matheusnepo.github.io/shelf-widget/v12/",
  books: ["The Will to Change", "Among the Thugs", "The Colossus of Maroussi", "Open City", "Design as Art", "Breakfast at Tiffany's", "Chronicles: Volume One", "The Children Act", "Giovanni's Room", "Stoner", "The Infinity Machine"],
  families: {"small": {"h": 152, "pieces": [["small-1.png", 33.25], ["small-2.png", 41.25], ["small-3.png", 21.5], ["small-4.png", 44.0]]}, "medium": {"h": 152, "pieces": [["medium-1.png", 41.25], ["medium-2.png", 50.75], ["medium-3.png", 26.25], ["medium-4.png", 54.75]]}, "large": {"h": 348, "pieces": [["large-1.png", 76.0], ["large-2.png", 93.75], ["large-3.png", 48.5], ["large-4.png", 101.5]]}, "extraLarge": {"h": 544, "pieces": [["extraLarge-1.png", 76.75], ["extraLarge-2.png", 94.75], ["extraLarge-3.png", 48.75], ["extraLarge-4.png", 102.5]]}, "extraWide": {"h": 348, "pieces": [["extraWide-1.png", 91.0], ["extraWide-2.png", 112.5], ["extraWide-3.png", 57.75], ["extraWide-4.png", 121.75]]}} };
const TOP = 10;   // pt over the tallest book

const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
// Black ground in both modes, like a shelf in the dark.
const GROUND = "#000000", INK = "#FFFFFF";
// A tap anywhere opens a new chat in Claude with the request ready: attach the photo of the spine and send.
const ADD = "https://claude.ai/new?q=" + encodeURIComponent("Adiciona este livro ao meu widget My Books (https://claude.ai/artifact/7AnNfpDSLSxg2pyLWVJdjh). Scripts e imagens: github.com/matheusnepo/matheusnepo.github.io, branch shelf-widget, leia o README. Foto da lombada:");
const dayNumber = now => { const d = new Date(now); return Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5); };

// Today's leaning book: a fixed shuffle (step 3, or another step that shares no factor with the count) of all books but the first,
// so each one leans once before any repeats and the lean never stays on the same book two days running.
function leanOf(spec, now) {
  const L = spec.leaners, m = L.length;
  let step = 3; while (m > 1 && gcd(step, m) !== 1) step++;
  return L[(dayNumber(now) * step) % m];
}
const gcd = (a, b) => b ? gcd(b, a % b) : a;

function pieces(ctx) {
  const spec = ctx.state.shelf, fam = ctx.family in FALLBACK.families ? ctx.family : "large";
  if (spec && spec.families && spec.families[fam]) {
    const f = spec.families[fam], set = f.lean[String(ctx.state.lean ?? spec.leaners[0])];
    if (set) return { base: spec.base, books: spec.books, h: f.h, list: set };
  }
  const f = FALLBACK.families[fam];
  return { base: FALLBACK.base, books: FALLBACK.books, h: f.h, list: f.pieces };
}

widget = {
  layout: 2,
  initialState: { shelf: null, lean: null }, refreshMinutes: 180,
  async load(ctx) {
    const r = await fetch(SPEC);
    if (!r.ok) throw new Error("shelf.json " + r.status);
    const s = await r.json();
    if (!s || !s.base || !Array.isArray(s.leaners) || !s.families) throw new Error("shelf.json has no shelf");
    ctx.state.shelf = s;
    // the day's leaning book is picked here, at the reload, so the picture never changes between reloads
    ctx.state.lean = leanOf(s, ctx.now);
  },
  // No timeline: each day has its own 4 pictures, and the iPhone downloads 8 at most, so days ahead are not drawn in
  // advance. load() picks the day's lean; it moves to the next book at the first refresh after midnight.
  render(ctx) {
    const p = pieces(ctx);
    // fullBleed: only the books, centered, cut by the bottom edge
    return VStack({ containerBackground: { linear: [GROUND, GROUND] }, fullBleed: true, color: INK, tint: INK, padding: 0, spacing: 0, ...FULL },
      ZStack({ ...FULL },
        VStack({ spacing: 0, ...FULL },
          Spacer({ minLength: TOP }),
          HStack({ spacing: 0, height: p.h, maxWidth: "infinity", align: "bottom", label: "Bookshelf, " + p.books.length + " books: " + p.books.join(", ") },
            p.list.map(([file, w]) => Image(p.base + file, { mode: "fit", media: true, width: w, height: p.h, label: "" })))),
        // the tap area: the whole widget but its outer 8 pt, drawn clear over the books
        VStack({ padding: 8, ...FULL },
          Link(ADD, Rectangle({ fill: { color: "#000000", opacity: 0.01 }, label: "Add a book", ...FULL })))));
  },
  extraWide: ctx => widget.render(ctx),
};

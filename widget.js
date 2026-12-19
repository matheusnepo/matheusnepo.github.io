// 2026 books: the spines of the books read this year, flat and at real proportions, on an off-white ground.
// The spines are drawn as images (each with its own typefaces), one per widget size, kept on GitHub.
// To add a book: draw its spine, export the images to a new version folder (v2, v3...) and change VERSION.
const VERSION = "v12";
const BASE = "https://raw.githubusercontent.com/matheusnepo/matheusnepo.github.io/shelf-widget/" + VERSION + "/";
const BOOKS = ["The Will to Change", "Among the Thugs", "The Colossus of Maroussi", "Open City", "Design as Art", "Breakfast at Tiffany's", "Chronicles: Volume One", "The Children Act", "Giovanni's Room", "Stoner", "The Infinity Machine"];
// The shelf comes as a few small pictures, each a group of books cut in the black gaps between them,
// so that iOS keeps every picture sharp. h: their height in points; w: each picture's width.
const SHELF = {"small": {"h": 152, "pieces": [{"file": "small-1.png", "w": 33.25}, {"file": "small-2.png", "w": 41.25}, {"file": "small-3.png", "w": 21.5}, {"file": "small-4.png", "w": 44.0}]}, "medium": {"h": 152, "pieces": [{"file": "medium-1.png", "w": 41.25}, {"file": "medium-2.png", "w": 50.75}, {"file": "medium-3.png", "w": 26.25}, {"file": "medium-4.png", "w": 54.75}]}, "large": {"h": 348, "pieces": [{"file": "large-1.png", "w": 76.0}, {"file": "large-2.png", "w": 93.75}, {"file": "large-3.png", "w": 48.5}, {"file": "large-4.png", "w": 101.5}]}, "extraLarge": {"h": 544, "pieces": [{"file": "extraLarge-1.png", "w": 76.75}, {"file": "extraLarge-2.png", "w": 94.75}, {"file": "extraLarge-3.png", "w": 48.75}, {"file": "extraLarge-4.png", "w": 102.5}]}, "extraWide": {"h": 348, "pieces": [{"file": "extraWide-1.png", "w": 91.0}, {"file": "extraWide-2.png", "w": 112.5}, {"file": "extraWide-3.png", "w": 57.75}, {"file": "extraWide-4.png", "w": 121.75}]}};
const TOP = 10;   // pt over the tallest book

const FULL = { maxWidth: "infinity", maxHeight: "infinity" };
const P = (light, dark) => ({ light, dark });
// Black ground in both modes, like a shelf in the dark.
const GROUND = "#000000", INK = "#FFFFFF", GRAY = "#FFFFFF99";
// A tap anywhere opens a new chat in Claude with the request ready: attach the photo of the spine and send.
const ADD = "https://claude.ai/new?q=" + encodeURIComponent("Adiciona este livro ao meu widget My Books (https://claude.ai/artifact/7AnNfpDSLSxg2pyLWVJdjh). Scripts e imagens: github.com/matheusnepo/matheusnepo.github.io, branch shelf-widget, leia o README. Foto da lombada:");
const midnights = (now, n = 3) => Array.from({ length: n }, (_, i) => { const d = new Date(now); return { at: new Date(d.getFullYear(), d.getMonth(), d.getDate() + i + 1).getTime() + 1000, state: {} }; });

widget = {
  layout: 2,
  initialState: {}, refreshMinutes: 720,
  timeline(ctx) { return midnights(ctx.now); },
  render(ctx) {
    const shelf = SHELF[ctx.family] ?? SHELF.large;
    // fullBleed: only the books, centered, cut by the bottom edge
    return VStack({ containerBackground: { linear: [GROUND, GROUND] }, fullBleed: true, color: INK, tint: INK, padding: 0, spacing: 0, ...FULL },
      ZStack({ ...FULL },
        VStack({ spacing: 0, ...FULL },
          Spacer({ minLength: TOP }),
          HStack({ spacing: 0, height: shelf.h, maxWidth: "infinity", align: "bottom", label: "Bookshelf, " + BOOKS.length + " books: " + BOOKS.join(", ") },
            shelf.pieces.map(p => Image(BASE + p.file, { mode: "fit", media: true, width: p.w, height: shelf.h, label: "" })))),
        // the tap area: the whole widget but its outer 8 pt, drawn clear over the books
        VStack({ padding: 8, ...FULL },
          Link(ADD, Rectangle({ fill: { color: "#000000", opacity: 0.01 }, label: "Add a book", ...FULL })))));
  },
  extraWide: ctx => widget.render(ctx),
};

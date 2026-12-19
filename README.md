Images for Mat's 2026 bookshelf widget ("My Books", iPhone widget artifact https://claude.ai/artifact/7AnNfpDSLSxg2pyLWVJdjh). Not part of the site.

## To add a book (for Claude, in a new chat)
1. Clone this branch: `git clone -b shelf-widget https://github.com/matheusnepo/matheusnepo.github.io`.
2. In `flat.py`, write a new spine function from Mat's photo: flat vector, no photo, effects, shadow or 3D. Match its real colors, typefaces and title size. Use its real thickness × height in mm, found online. A white spine is always OFFWHITE. Append it to `BOOKS`.
3. Fonts: `npm i` the @fontsource packages that `flat.py` names into ~/fonts, or fix the paths in `FONT`.
4. Run `export3.py`. It writes the 4 slices per family and spec.json. Commit them into a new folder `vN+1/` and push.
5. Change the artifact's widget.js: set `VERSION`, `SHELF` (from spec.json) and `BOOKS`. Then run the iphone-widget-builder checks and update the artifact.

Locked look: black ground, books centered at real proportions, 1 pt gaps, bleeding off the bottom, Open City leaning 7°, no title.

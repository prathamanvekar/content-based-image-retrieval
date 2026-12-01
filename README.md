# Content-Based Image Retrieval: A Guide

A responsive, dependency-free article website made from the supplied Word document. All article text, section labels, figures, captions, equations, code lines, and reference links retain their original order. The document's navy and teal colours and light code background carry through to the website. Article typography uses Google Sans as requested.

## Open locally

Open `index.html` directly in a browser. For a local HTTP preview, run from this folder:

```powershell
python -m http.server 8000 --bind 127.0.0.1
```

Then open http://127.0.0.1:8000. Stop the server with Ctrl+C.

## Files

- `index.html` — complete article, available even without JavaScript.
- `styles.css` — responsive layout, typography, and print styles.
- `script.js` — active section navigation, mobile contents collapse, and copy-code button.
- `assets/images/` — seven unchanged PNG files extracted from the DOCX.
- `scripts/build.py` — optional reproducible converter, using only Python's standard library.
- `Content-Based_Image_Retrieval_A_Guide.docx` — original source document.

To regenerate `index.html` and images after changing the source document:

```powershell
python scripts/build.py
```

The generated HTML can also be edited directly; rebuilding replaces those edits. CSS and JavaScript are kept separately and are not overwritten by rebuilding.

The article has no remote runtime dependencies. Google Sans is self-hosted in `assets/fonts/` with its SIL Open Font License, with Segoe UI and Arial as fallbacks. Code and equations retain their specialised fonts. Reference links open their original external sources. Figures link to their local original-resolution images. Clipboard support depends on the browser and is progressively enabled on supported secure contexts, including localhost.

## Validation

Compared all 141 source text blocks/code lines and all 13 external reference URLs against the rendered article, in order. Verified the seven extracted images byte for byte. Tested in Chrome at 1440, 768, 390, and 320 pixels wide: no page overflow, failed asset requests, or JavaScript errors. Tested contents navigation, code copying, and article availability with JavaScript disabled. Equations and code scroll within their own containers where necessary.

No Git repository, hosted site, or deployment was created.

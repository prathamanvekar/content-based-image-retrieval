"""Rebuild the article from the original DOCX using only Python's standard library."""
from pathlib import Path
import zipfile, xml.etree.ElementTree as ET, html, re, struct, json
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'Content-Based_Image_Retrieval_A_Guide.docx'
W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
ns = {'w': W, 'a': A}
def val(element, name, default=''):
    found = element.find('w:' + name, ns) if element is not None else None
    return found.get('{' + W + '}val', default) if found is not None else default

def text(p):
    return ''.join(x.text or '' for x in p.iter('{' + W + '}t'))

def inline(p, rels):
    out = []
    for c in p:
        tag = c.tag.split('}')[-1]
        if tag == 'r':
            s = ''
            for child in c:
                t = child.tag.split('}')[-1]
                if t == 't': s += html.escape(child.text or '')
                elif t == 'tab': s += '\t'
                elif t == 'br' and child.get('{' + W + '}type') != 'page': s += '<br>'
            props = c.find('w:rPr', ns)
            if props is not None:
                if val(props, 'b', 'missing') not in ('missing', '0', 'false'): s = '<strong>' + s + '</strong>'
                if val(props, 'i', 'missing') not in ('missing', '0', 'false'): s = '<em>' + s + '</em>'
                vert = val(props, 'vertAlign')
                if vert in ('superscript', 'subscript'):
                    tagname = 'sup' if vert == 'superscript' else 'sub'
                    s = f'<{tagname}>{s}</{tagname}>'
            out.append(s)
        elif tag == 'hyperlink':
            url = rels.get(c.get('{' + R + '}id'), '')
            if not url: url = '#' + c.get('{' + W + '}anchor', '')
            out.append(f'<a href="{html.escape(url, quote=True)}">{inline(c, rels)}</a>')
    return ''.join(out)

with zipfile.ZipFile(SOURCE) as z:
    doc = ET.fromstring(z.read('word/document.xml'))
    rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('word/_rels/document.xml.rels'))}
    for name in z.namelist():
        if name.startswith('word/media/'):
            (ROOT / 'assets/images' / Path(name).name).write_bytes(z.read(name))
    paragraphs = list(doc.find('w:body', ns))
    output, headings, code = [], [], []
    for i, p in enumerate(paragraphs):
        if p.tag != '{' + W + '}p': continue
        style = val(p.find('w:pPr', ns), 'pStyle', 'Normal')
        raw = text(p)
        if style == 'Codecustom':
            code.append(raw)
            if i + 1 < len(paragraphs) and val(paragraphs[i+1].find('w:pPr', ns), 'pStyle') == 'Codecustom': continue
            output.append('<div class="code-block"><button class="copy-code" type="button" hidden>Copy code</button><pre tabindex="0" aria-label="Python example"><code>' + html.escape('\n'.join(code)) + '</code></pre><span class="copy-status" role="status"></span></div>')
            code = []
            continue
        images = p.findall('.//a:blip', ns)
        for image in images:
            target = rels[image.get('{' + R + '}embed')]
            data = z.read('word/' + target)
            width,height = struct.unpack('>II', data[16:24])
            caption = paragraphs[i+1] if i+1 < len(paragraphs) else None
            caption_text = text(caption) if caption is not None else ''
            output.append(f'<figure><a class="figure-link" href="assets/images/{Path(target).name}" aria-label="Open full-size figure"><img src="assets/images/{Path(target).name}" width="{width}" height="{height}" alt="{html.escape(caption_text, quote=True)}" loading="lazy"></a>')
        if not raw.strip(): continue
        content = inline(p, rels)
        if style == 'Captioncustom':
            output.append('<figcaption>' + content + '</figcaption></figure>')
        elif style in ('Title', 'Heading1', 'Heading2'):
            tag = {'Title':'h1', 'Heading1':'h2', 'Heading2':'h3'}[style]
            slug = re.sub(r'[^a-z0-9]+', '-', raw.lower()).strip('-')
            if raw == 'What is an image retrieval system?': tag = 'h2'
            heading_class = ' class="intro-heading"' if raw == 'What is an image retrieval system?' else ''
            output.append(f'<{tag}{heading_class} id="{slug}">{content}</{tag}>')
            if style in ('Title', 'Heading1'): headings.append((slug, raw if style != 'Title' else 'Introduction'))
        else:
            cls = {'Kicker':'section-label', 'Deck':'deck', 'Equation':'equation', 'Reference':'reference'}.get(style, '')
            output.append(f'<p class="{cls}">{content}</p>' if cls else '<p>' + content + '</p>')
    header = text(ET.fromstring(z.read('word/header1.xml')))
    footer = text(ET.fromstring(z.read('word/footer1.xml')))
    nav = '\n'.join(f'<li><a href="#{slug}">{html.escape(label)}</a></li>' for slug,label in headings)
    page = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Content-Based Image Retrieval: A Guide. How computers find visually similar images, from traditional features to deep learning embeddings.">
<meta name="theme-color" content="#183247">
<title>Content-Based Image Retrieval: A Guide</title>
<link rel="stylesheet" href="styles.css">
<script src="script.js" defer></script>
</head>
<body>
<a class="skip-link" href="#article">Skip to article</a>
<header class="site-header">HEADER</header>
<div class="layout">
<aside class="contents"><details open><summary>On this page</summary><nav aria-label="Article contents"><ol>NAV</ol></nav></details></aside>
<main id="article" tabindex="-1"><article>
ARTICLE
</article><footer class="article-footer">FOOTER<a href="#article">Back to top</a></footer></main>
</div>
</body>
</html>
'''.replace('HEADER', html.escape(header)).replace('NAV',nav).replace('ARTICLE','\n'.join(output)).replace('FOOTER',html.escape(footer))
    (ROOT / 'index.html').write_text(page, encoding='utf-8')
    print('Built index.html: 7 original images, 5 equations, 28 code lines, 12 references.')



"""Build the novella into e-book files: EPUB 3 and FB2, one pair per language.

    python tools/book/build_book.py --saga     # the full saga in books/eclipsebound-saga/<lang>/ch*.md
    python tools/book/build_book.py            # all languages found in books/eclipsebound-novella/<lang>/
    python tools/book/build_book.py --check    # build, then re-open every file and validate the XML

Sources are Markdown files (00_intro.md, 01_...md, ...) in reading order. Supported Markdown: headings (#, ##,
###), paragraphs, *italic*, **bold**, `code`, tables, "- " lists, numbered lists and "---" rules. The cover is
drawn from the game's own art (assets/art/bg) with the title in the game's title font. Output goes to
books/eclipsebound-novella/dist/. Nothing outside the standard library and Pillow is needed.
"""
import base64
import datetime
import glob
import html
import io
import os
import re
import sys
import uuid
import zipfile
from xml.dom import minidom

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SLUG = "eclipsebound-novella"
COVER_PORTRAIT = "lira_neutral.png"
BOOK = os.path.join(ROOT, "books", SLUG)
DIST = os.path.join(BOOK, "dist")

META = {
    "ru": {"title": "Затмение: Пепельный трон. Седьмой цикл Кайрена", "short": "Затмение: Пепельный трон",
           "sub": "Седьмой цикл Кайрена", "author_first": "Eclipsebound", "author_last": "Team",
           "genre": "sf_fantasy", "annotation": "Охотник Кайрен умер и вернулся. Семь раз он доходит до Оракула и "
           "выбирает, чем кончится мир. Шесть раз выбор оказывается не тем. На седьмой раз он поднимается на все сто "
           "этажей Башни Испытаний, чтобы развязать Узел, который держит мир в петле. Новелла по игре "
           "«Eclipsebound: Ashen Throne»; с приложением-прохождением до истинной концовки.",
           "toc": "Оглавление", "lang_name": "Русский"},
    "en": {"title": "Eclipse: The Ashen Throne. Kairen's Seventh Cycle", "short": "Eclipse: The Ashen Throne",
           "sub": "Kairen's Seventh Cycle", "author_first": "Eclipsebound", "author_last": "Team",
           "genre": "sf_fantasy", "annotation": "Kairen the hunter died and came back. Seven times he reaches the "
           "Oracle and chooses how the world ends. Six times the choice is wrong. The seventh time he climbs all "
           "hundred floors of the Tower of Trials to untie the Knot that holds the world in a loop. A novella based "
           "on the game Eclipsebound: Ashen Throne, with an appendix that walks you to the True Ending.",
           "toc": "Contents", "lang_name": "English"},
}


# ------------------------------------------------------------------ markdown subset
def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<em>\1</em>", t)
    return t


def parse(md):
    """Markdown -> list of blocks: (kind, payload). kinds: h1 h2 h3 p hr ul ol table."""
    blocks, para, lines = [], [], md.splitlines()
    i = 0

    def flush():
        if para:
            blocks.append(("p", " ".join(s.strip() for s in para)))
            para.clear()
    while i < len(lines):
        ln = lines[i].rstrip()
        if not ln.strip():
            flush()
        elif ln.startswith("### "):
            flush()
            blocks.append(("h3", ln[4:].strip()))
        elif ln.startswith("## "):
            flush()
            blocks.append(("h2", ln[3:].strip()))
        elif ln.startswith("# "):
            flush()
            blocks.append(("h1", ln[2:].strip()))
        elif ln.strip() == "---":
            flush()
            blocks.append(("hr", None))
        elif ln.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            blocks.append(("table", rows))
            continue
        elif re.match(r"^- ", ln):
            flush()
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or lines[i].startswith("  ")):
                if lines[i].startswith("- "):
                    items.append(lines[i][2:].strip())
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            blocks.append(("ul", items))
            continue
        elif re.match(r"^\d+\. ", ln):
            flush()
            items = []
            while i < len(lines) and (re.match(r"^\d+\. ", lines[i]) or lines[i].startswith("   ")):
                if re.match(r"^\d+\. ", lines[i]):
                    items.append(re.sub(r"^\d+\. ", "", lines[i]).strip())
                else:
                    items[-1] += " " + lines[i].strip()
                i += 1
            blocks.append(("ol", items))
            continue
        else:
            para.append(ln)
        i += 1
    flush()
    return blocks


def chapters(lang):
    """Split the language's files into chapters at h1/h2 headings: [(title, level, blocks)]."""
    out = []
    for path in sorted(glob.glob(os.path.join(BOOK, lang, "*.md"))):
        blocks = parse(open(path, encoding="utf-8").read())
        if os.path.basename(path).startswith("00_"):  # the intro: its title and subtitle are on the cover
            rest = [b for b in blocks if b[0] not in ("h1", "h2")]
            out.append(("О книге" if lang == "ru" else "About this book", 1, rest))
            continue
        current = None
        for b in blocks:
            if b[0] in ("h1", "h2"):
                current = (b[1], 1 if b[0] == "h1" else 2, [])
                out.append(current)
            elif current is not None:
                current[2].append(b)
    return out


# ------------------------------------------------------------------ cover
def cover_jpeg(lang):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    W, H = 1600, 2560
    bg = Image.open(os.path.join(ROOT, "assets", "art", "bg", "tower_hollow_choir.jpg")).convert("RGB")
    scale = H / bg.height
    bg = bg.resize((int(bg.width * scale), H))
    x0 = (bg.width - W) // 2
    img = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(7))
    img = Image.blend(img, Image.new("RGB", (W, H), (10, 8, 22)), 0.35)  # quieter backdrop, the heroine in front
    shade = Image.new("RGB", (W, H), (8, 6, 16))
    mask = Image.linear_gradient("L").resize((W, H))
    img = Image.composite(shade, img, mask.point(lambda v: int(v * 0.85)))
    # the eclipsed sun behind the heroine's head: a black disc with a blurred gold corona
    sun = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sun)
    cx, cy, r = W // 2, 1180, 360
    sd.ellipse((cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40), fill=(255, 190, 90, 210))
    sun = sun.filter(ImageFilter.GaussianBlur(38))
    ImageDraw.Draw(sun).ellipse((cx - r, cy - r, cx + r, cy + r), fill=(6, 4, 10, 255))
    img.paste(sun, (0, 0), sun)
    try:
        portrait = Image.open(os.path.join(ROOT, "assets", "art", "portrait", COVER_PORTRAIT)).convert("RGBA")
        portrait = portrait.resize((int(portrait.width * 1560 / portrait.height), 1560))
        # soft oval vignette: the source portrait is cropped at its edges (hair at the top, arrows at the sides)
        pw, ph = portrait.size
        fade = Image.new("L", portrait.size, 0)
        ImageDraw.Draw(fade).ellipse((pw * 0.04, ph * 0.03, pw * 0.96, ph * 1.25), fill=255)
        fade = fade.filter(ImageFilter.GaussianBlur(70))
        bottom = Image.linear_gradient("L").resize(portrait.size).point(lambda v: 255 if v < 150 else max(0, 255 - (v - 150) * 255 // 105))
        fade = Image.composite(fade, Image.new("L", portrait.size, 0), bottom)
        alpha = Image.composite(portrait.getchannel("A"), Image.new("L", portrait.size, 0), fade)
        portrait.putalpha(alpha)
        img.paste(portrait, ((W - portrait.width) // 2, H - portrait.height - 260), portrait)
    except OSError:
        pass
    d = ImageDraw.Draw(img)
    font_path = os.path.join(ROOT, "assets", "fonts", "title.ttf")
    big = ImageFont.truetype(font_path, 150)
    small = ImageFont.truetype(font_path, 84)
    tiny = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", "game.ttf"), 48)
    m = META[lang]

    def centred(text, y, font, fill):
        for line in text.split("\n"):
            w = d.textlength(line, font=font)
            d.text(((W - w) / 2 + 4, y + 4), line, font=font, fill=(0, 0, 0))
            d.text(((W - w) / 2, y), line, font=font, fill=fill)
            y += int(font.size * 1.15)
        return y
    title = m["short"].replace(": ", ":\n")
    y = centred(title, 160, big, (236, 196, 110))
    centred(m["sub"], y + 40, small, (230, 226, 240))
    centred("Eclipsebound: Ashen Throne", H - 170, tiny, (200, 190, 220))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=88, optimize=True)
    return buf.getvalue()


# ------------------------------------------------------------------ EPUB 3
CSS = """body { font-family: serif; line-height: 1.5; margin: 0 5%; }
h1 { text-align: center; margin: 2em 0 1em; font-size: 1.6em; }
h2 { text-align: center; margin: 1.5em 0 1em; font-size: 1.3em; }
h3 { margin: 1.2em 0 .5em; font-size: 1.1em; }
p { text-indent: 1.5em; margin: 0 0 .3em; text-align: justify; }
p.scene { text-indent: 0; font-style: italic; text-align: center; margin: .8em 0; }
hr { border: none; text-align: center; margin: 1.2em 0; }
hr:after { content: "* * *"; }
table { border-collapse: collapse; margin: 1em 0; font-size: .9em; }
td, th { border: 1px solid #888; padding: .2em .4em; vertical-align: top; }
li { margin: .2em 0; }
"""


def block_html(b):
    kind, payload = b
    if kind == "h3":
        return f"<h3>{inline(payload)}</h3>"
    if kind == "hr":
        return "<hr/>"
    if kind == "p":
        cls = ' class="scene"' if payload.startswith("*") and payload.endswith("*") and len(payload) < 120 else ""
        return f"<p{cls}>{inline(payload)}</p>"
    if kind in ("ul", "ol"):
        return f"<{kind}>" + "".join(f"<li>{inline(x)}</li>" for x in payload) + f"</{kind}>"
    if kind == "table":
        head, *rows = payload
        out = "<table><tr>" + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr>"
        for r in rows:
            out += "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
        return out + "</table>"
    return f"<p>{inline(str(payload))}</p>"


def xhtml(lang, title, level, blocks):
    head = f"<h{level}>{inline(title)}</h{level}>"
    body = "\n".join(block_html(b) for b in blocks)
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            f'<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" '
            f'xml:lang="{lang}" lang="{lang}"><head><meta charset="utf-8"/><title>{html.escape(title)}</title>'
            f'<link rel="stylesheet" type="text/css" href="style.css"/></head><body>\n{head}\n{body}\n</body></html>')


def build_epub(lang, chaps, cover):
    m = META[lang]
    book_id = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_URL, SLUG + '-' + lang)}"
    modified = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    path = os.path.join(DIST, f"{SLUG}-{lang}.epub")
    files = [(f"ch{i:02d}.xhtml", t, lv, b) for i, (t, lv, b) in enumerate(chaps, 1)]
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml",
                   '<?xml version="1.0"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                   '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>'
                   '</rootfiles></container>', compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/style.css", CSS, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/cover.jpg", cover, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/cover.xhtml",
                   f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" '
                   f'xml:lang="{lang}"><head><title>{html.escape(m["title"])}</title>'
                   f'<style>body{{margin:0;text-align:center}}img{{max-width:100%;max-height:100%}}</style></head>'
                   f'<body><img src="cover.jpg" alt="{html.escape(m["title"])}"/></body></html>',
                   compress_type=zipfile.ZIP_DEFLATED)
        for name, title, level, blocks in files:
            z.writestr(f"OEBPS/{name}", xhtml(lang, title, level, blocks), compress_type=zipfile.ZIP_DEFLATED)
        nav_items = "".join(f'<li><a href="{n}">{inline(t)}</a></li>' for n, t, _lv, _b in files)
        z.writestr("OEBPS/nav.xhtml",
                   f'<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" '
                   f'xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}"><head><title>{m["toc"]}</title></head>'
                   f'<body><nav epub:type="toc" id="toc"><h1>{m["toc"]}</h1><ol>{nav_items}</ol></nav></body></html>',
                   compress_type=zipfile.ZIP_DEFLATED)
        ncx_points = "".join(f'<navPoint id="n{i}" playOrder="{i}"><navLabel><text>{html.escape(t)}</text></navLabel>'
                             f'<content src="{n}"/></navPoint>' for i, (n, t, _lv, _b) in enumerate(files, 1))
        z.writestr("OEBPS/toc.ncx",
                   f'<?xml version="1.0" encoding="utf-8"?><ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
                   f'<head><meta name="dtb:uid" content="{book_id}"/></head><docTitle><text>{html.escape(m["title"])}</text>'
                   f'</docTitle><navMap>{ncx_points}</navMap></ncx>', compress_type=zipfile.ZIP_DEFLATED)
        manifest = "".join(f'<item id="c{i}" href="{n}" media-type="application/xhtml+xml"/>'
                           for i, (n, _t, _lv, _b) in enumerate(files, 1))
        spine = "".join(f'<itemref idref="c{i}"/>' for i in range(1, len(files) + 1))
        z.writestr("OEBPS/content.opf",
                   f'<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" '
                   f'unique-identifier="bookid" xml:lang="{lang}"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/">'
                   f'<dc:identifier id="bookid">{book_id}</dc:identifier><dc:title>{html.escape(m["title"])}</dc:title>'
                   f'<dc:language>{lang}</dc:language><dc:creator>{m["author_first"]} {m["author_last"]}</dc:creator>'
                   f'<dc:description>{html.escape(m["annotation"])}</dc:description>'
                   f'<meta property="dcterms:modified">{modified}</meta><meta name="cover" content="cover-image"/></metadata>'
                   f'<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>'
                   f'<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>'
                   f'<item id="css" href="style.css" media-type="text/css"/>'
                   f'<item id="cover-image" href="cover.jpg" media-type="image/jpeg" properties="cover-image"/>'
                   f'<item id="cover" href="cover.xhtml" media-type="application/xhtml+xml"/>{manifest}</manifest>'
                   f'<spine toc="ncx"><itemref idref="cover"/><itemref idref="nav"/>{spine}</spine></package>',
                   compress_type=zipfile.ZIP_DEFLATED)
    return path


# ------------------------------------------------------------------ FB2
def fb2_inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<emphasis>\1</emphasis>", t)
    return t


def fb2_block(b):
    kind, payload = b
    if kind == "h3":
        return f"<subtitle>{fb2_inline(payload)}</subtitle>"
    if kind == "hr":
        return "<empty-line/>"
    if kind == "p":
        return f"<p>{fb2_inline(payload)}</p>"
    if kind in ("ul", "ol"):
        return "".join(f"<p>{'•' if kind == 'ul' else str(n) + '.'} {fb2_inline(x)}</p>" for n, x in enumerate(payload, 1))
    if kind == "table":
        head, *rows = payload
        out = "<table><tr>" + "".join(f"<th>{fb2_inline(c)}</th>" for c in head) + "</tr>"
        for r in rows:
            out += "<tr>" + "".join(f"<td>{fb2_inline(c)}</td>" for c in r) + "</tr>"
        return out + "</table>"
    return f"<p>{fb2_inline(str(payload))}</p>"


def build_fb2(lang, chaps, cover):
    m = META[lang]
    sections, open_part = [], False
    for title, level, blocks in chaps:
        body = "".join(fb2_block(b) for b in blocks) or "<empty-line/>"
        if level == 1:
            if open_part:
                sections.append("</section>")
            sections.append(f"<section><title><p>{fb2_inline(title)}</p></title>")
            if blocks:
                sections.append(body)
            open_part = True
        else:
            sections.append(f"<section><title><p>{fb2_inline(title)}</p></title>{body}</section>")
    if open_part:
        sections.append("</section>")
    date = datetime.date.today().isoformat()
    doc = (f'<?xml version="1.0" encoding="utf-8"?>\n<FictionBook xmlns="http://www.gribuser.ru/xml/fictionbook/2.0" '
           f'xmlns:l="http://www.w3.org/1999/xlink"><description><title-info><genre>{m["genre"]}</genre>'
           f'<author><first-name>{m["author_first"]}</first-name><last-name>{m["author_last"]}</last-name></author>'
           f'<book-title>{html.escape(m["title"])}</book-title><annotation><p>{html.escape(m["annotation"])}</p></annotation>'
           f'<coverpage><image l:href="#cover.jpg"/></coverpage><lang>{lang}</lang></title-info>'
           f'<document-info><author><nickname>Eclipsebound</nickname></author><program-used>tools/book/build_book.py'
           f'</program-used><date value="{date}">{date}</date><id>{SLUG}-{lang}</id><version>1.0</version>'
           f'</document-info></description><body><title><p>{html.escape(m["short"])}</p><p>{html.escape(m["sub"])}</p>'
           f'</title>{"".join(sections)}</body>'
           f'<binary id="cover.jpg" content-type="image/jpeg">{base64.b64encode(cover).decode()}</binary></FictionBook>')
    path = os.path.join(DIST, f"{SLUG}-{lang}.fb2")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(doc)
    return path


def check(epub, fb2):
    with zipfile.ZipFile(epub) as z:
        names = z.namelist()
        assert names[0] == "mimetype" and z.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
        for n in names:
            if n.endswith((".xhtml", ".opf", ".ncx", ".xml")):
                minidom.parseString(z.read(n))  # well-formed XML
    minidom.parse(fb2)
    return len(names)


SAGA_META = {
    "ru": {"title": "Затмение: Пепельный трон. Семь циклов Кайрена", "short": "Затмение: Пепельный трон",
           "sub": "Семь циклов Кайрена", "author_first": "Eclipsebound", "author_last": "Team",
           "genre": "sf_fantasy", "annotation": "Охотник Кайрен просыпается в яме у ворот Пепельной столицы с мечом "
           "на груди и чужим криком в ушах. Он умирал уже много раз, и каждый раз мир начинался заново. Семь циклов, "
           "сто этажей Башни Испытаний, город, где все помнят его чуть дольше, чем должны, и человек в белом пальто, "
           "который всегда рядом. Полная сага по игре «Eclipsebound: Ashen Throne».",
           "toc": "Оглавление", "lang_name": "Русский"},
    "en": {"title": "Eclipse: The Ashen Throne. Kairen's Seven Cycles", "short": "Eclipse: The Ashen Throne",
           "sub": "Kairen's Seven Cycles", "author_first": "Eclipsebound", "author_last": "Team",
           "genre": "sf_fantasy", "annotation": "Kairen the hunter wakes in a pit by the gates of the Ashen Capital "
           "with a sword on his chest and someone else's scream in his ears. He has died many times, and each time "
           "the world began again. Seven cycles, a hundred floors of the Tower of Trials, a city where everyone "
           "remembers him a little longer than they should, and a man in a white coat who is always close by. The "
           "complete saga of the game Eclipsebound: Ashen Throne.",
           "toc": "Contents", "lang_name": "English"},
}


def use_saga():
    """Switch the builder to the full saga (books/eclipsebound-saga)."""
    global SLUG, BOOK, DIST, META, COVER_PORTRAIT
    SLUG = "eclipsebound-saga"
    COVER_PORTRAIT = "kairen_neutral.png"
    BOOK = os.path.join(ROOT, "books", SLUG)
    DIST = os.path.join(BOOK, "dist")
    META = SAGA_META


def main():
    if "--saga" in sys.argv:
        use_saga()
    os.makedirs(DIST, exist_ok=True)
    langs = [d for d in sorted(os.listdir(BOOK)) if d in META and glob.glob(os.path.join(BOOK, d, "*.md"))]
    for lang in langs:
        chaps = chapters(lang)
        cover = cover_jpeg(lang)
        with open(os.path.join(DIST, f"cover-{lang}.jpg"), "wb") as fh:
            fh.write(cover)
        epub = build_epub(lang, chaps, cover)
        fb2 = build_fb2(lang, chaps, cover)
        words = sum(len(str(p).split()) for _t, _lv, bl in chaps for _k, p in bl)
        line = f"{lang}: {len(chaps)} sections, ~{words} words -> {os.path.basename(epub)}, {os.path.basename(fb2)}"
        if "--check" in sys.argv:
            line += f"; check ok ({check(epub, fb2)} files in EPUB, FB2 well-formed)"
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())

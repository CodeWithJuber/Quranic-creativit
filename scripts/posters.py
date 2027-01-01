"""Build the four zoomable poster pages from one source each.

posters/poster-N.svg   the drawing
posters/viewer.html    the page every poster shares
posters/posters.json   title, description and output path
posters/fonts/         the embedded fonts and their licence

Used by build.py. Standard library only.
"""
import base64
import hashlib
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTERS = ROOT / "posters"
FONTS = POSTERS / "fonts"
FAMILIES = {"fraunces": "Fraunces", "inter": "Inter", "jetbrainsmono": "JetBrains Mono"}
# Font size of the text that carries each part of a card.
PARTS = {"10": "badge", "17": "title", "13.8": "body", "10.8": "source"}
TEXT = re.compile(r"<text\b([^>]*)>(.*?)</text>", re.S)
PDF = "skills/apply-workflow/assets/posters.pdf"
PDF_STAMP = POSTERS / "pdf-source.sha256"


def posters():
    return json.loads((POSTERS / "posters.json").read_text(encoding="utf8"))


def font_faces():
    rules = []
    for path in sorted(FONTS.glob("*.woff2")):
        family, weight = path.stem.split("-")
        rules.append("  @font-face { font-family:'%s'; font-weight:%s; "
                     "src:url(data:font/woff2;base64,%s) format('woff2'); }"
                     % (FAMILIES[family], weight, base64.b64encode(path.read_bytes()).decode()))
    return "\n".join(rules)


def drawing(name):
    return (POSTERS / name).read_text(encoding="utf8").strip()


def cards(svg):
    """Read the boxes back out of the drawing as (badge, title, body, source)."""
    found = []
    for attrs, content in TEXT.findall(svg):
        size = re.search(r'font-size="([\d.]+)"', attrs)
        part = PARTS.get(size.group(1)) if size else None
        if not part:
            continue
        text = html.unescape(re.sub(r"<[^>]+>", " ", content)).strip()
        if part == "badge":
            found.append({key: [] for key in PARTS.values()})
        if found:
            found[-1][part].append(text)
    return [{key: " ".join(lines) for key, lines in card.items()} for card in found]


def text_view(svg):
    out = []
    for card in cards(svg):
        card = {key: html.escape(value, quote=False) for key, value in card.items()}
        out.append("  <h3>%s: %s</h3>" % (card["badge"], card["title"]))
        out.append("  <p>%s</p>" % card["body"])
        if card["source"]:
            out.append('  <p class="src">%s</p>' % card["source"])
    return "\n".join(out)


def page(poster, template, fonts):
    svg = drawing(poster["source"])
    label = '<svg id="poster" tabindex="0" role="img" aria-label="%s" ' % html.escape(
        poster["title"] + ". " + poster["description"])
    fields = {"title": html.escape(poster["title"], quote=False), "fonts": fonts,
              "svg": svg.replace("<svg ", label, 1), "cards": text_view(svg)}
    return re.sub(r"\{\{(\w+)\}\}", lambda m: fields[m.group(1)], template)


def generated():
    template = (POSTERS / "viewer.html").read_text(encoding="utf8")
    licence = (FONTS / "OFL.txt").read_text(encoding="utf8")
    fonts = font_faces()
    files = {}
    for poster in posters():
        files[poster["output"]] = page(poster, template, fonts)
        # Every skill is also distributed alone, so each needs the licence beside its poster.
        files[str(Path(poster["output"]).parent / "FONTS-LICENSE.txt")] = licence
    return files


def pdf_source_hash():
    """Fingerprint of everything the PDF is drawn from."""
    digest = hashlib.sha256()
    for path in [POSTERS / p["source"] for p in posters()] + sorted(FONTS.glob("*.woff2")):
        digest.update(path.name.encode() + b"\0" + path.read_bytes())
    return digest.hexdigest()


def pdf_is_current():
    return PDF_STAMP.is_file() and PDF_STAMP.read_text(encoding="utf8").strip() == pdf_source_hash()


if __name__ == "__main__":
    # Used by render_pdf.js, which needs the same drawings and fonts without the viewer.
    print(json.dumps({"fonts": font_faces(), "svgs": [drawing(p["source"]) for p in posters()],
                      "hash": pdf_source_hash(), "pdf": PDF}))

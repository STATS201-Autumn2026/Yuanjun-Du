"""Editable PPTX: background art without text + one editable text box per text line.
Usage: python build_pptx.py poster.pdf notext.pdf out.pptx styles.json"""
import sys, io, json
from pathlib import Path
import pymupdf as fitz
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE

src, notext, out = sys.argv[1:4]
PT2EMU = 12700
doc = fitz.open(src); page = doc[0]
W, H = page.rect.width, page.rect.height

bg = fitz.open(notext)[0].get_pixmap(dpi=110)
bg_png = io.BytesIO(bg.tobytes("png"))

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(int(W * PT2EMU)), Emu(int(H * PT2EMU))
s = prs.slides.add_slide(prs.slide_layouts[6])
s.shapes.add_picture(bg_png, 0, 0, prs.slide_width, prs.slide_height)

# Chromium prints variable font weights as unnamed Type 3 subsets. Match
# each run to the style measured at the same coordinates in the poster HTML.
styles = json.loads(Path(sys.argv[4]).read_text())
def print_style(span):
    x0, y0, x1, y1 = span["bbox"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    def distance(region):
        a,b,c,d = region[:4]
        dx=max(a-cx, cx-c, 0); dy=max(b-cy, cy-d, 0)
        return (dx*dx+dy*dy, abs((b+d)/2-cy), c-a)
    match=min(styles, key=distance)
    return match[4],match[5]

n = 0
for b in page.get_text("dict")["blocks"]:
    for line in b.get("lines", []):
        spans = [sp for sp in line["spans"] if sp["text"].strip()]
        if not spans:
            continue
        x0, y0, x1, y1 = line["bbox"]
        if line["dir"] != (1.0, 0.0):  # rotated axis label: keep in background
            continue
        tb = s.shapes.add_textbox(Emu(int(x0 * PT2EMU)), Emu(int(y0 * PT2EMU)),
                                  Emu(int((x1 - x0) * 1.04 * PT2EMU + 2 * PT2EMU)), Emu(int((y1 - y0) * PT2EMU)))
        tf = tb.text_frame
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.word_wrap = False
        tf.auto_size = MSO_AUTO_SIZE.NONE
        p = tf.paragraphs[0]
        for sp in line["spans"]:
            r = p.add_run(); r.text = sp["text"]
            f = r.font; f.size = Pt(round(sp["size"], 1))
            f.name = "Arial"
            weight, style = print_style(sp)
            f.italic = style == "italic"
            f.bold = weight >= 650
            c = sp["color"]; f.color.rgb = RGBColor((c >> 16) & 255, (c >> 8) & 255, c & 255)
        n += 1
# Link rectangles sit over the QR codes and source labels, matching the print PDF.
for link in page.get_links():
    if not link.get("uri"):
        continue
    rect = link["from"]
    box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, *[Emu(round(v * PT2EMU)) for v in (rect.x0, rect.y0, rect.width, rect.height)])
    box.name = "Resource link " + link["uri"].rsplit("/", 1)[-1]
    box.line.fill.background()
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(255, 255, 255)
    alpha = OxmlElement("a:alpha")
    alpha.set("val", "0")
    box._element.spPr.solidFill.srgbClr.append(alpha)
    box.click_action.hyperlink.address = link["uri"]
prs.save(out)
print("text boxes:", n)

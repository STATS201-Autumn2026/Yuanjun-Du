"""Editable PPTX: background art without text + one editable text box per text line.
Usage: python build_pptx.py poster.pdf notext.pdf out.pptx"""
import sys, fitz
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_AUTO_SIZE

src, notext, out = sys.argv[1:4]
PT2EMU = 12700
doc = fitz.open(src); page = doc[0]
W, H = page.rect.width, page.rect.height

bg = fitz.open(notext)[0].get_pixmap(dpi=110)
bg.save("bg.png")

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(int(W * PT2EMU)), Emu(int(H * PT2EMU))
s = prs.slides.add_slide(prs.slide_layouts[6])
s.shapes.add_picture("bg.png", 0, 0, prs.slide_width, prs.slide_height)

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
            f.name = "Nunito"
            f.italic = bool(sp["flags"] & 2) or "Italic" in sp["font"]
            f.bold = bool(sp["flags"] & 16) or "Bold" in sp["font"]
            c = sp["color"]; f.color.rgb = RGBColor((c >> 16) & 255, (c >> 8) & 255, c & 255)
        n += 1
prs.save(out)
print("text boxes:", n)

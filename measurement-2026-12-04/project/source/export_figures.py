"""Export each drawing as a cropped vector PDF and encode the editable method map."""
import base64
from pathlib import Path
from urllib.parse import quote
import zlib
from reportlab.pdfgen.canvas import Canvas
from figures import fig1, fig2, fig3, fig4, TITLES
from graphics import ROOT
from map import make_map


def export_pdf(art, stem, title):
    path = ROOT / 'figures' / f'{stem}.pdf'
    cv = Canvas(str(path), pagesize=(art.w, art.h), invariant=True)
    cv.setTitle(title)
    cv.setAuthor('Yuanjun Du')
    art.pdf(cv, 0, art.h)
    cv.showPage()
    cv.save()


if __name__ == '__main__':
    for i, (draw, title) in enumerate(zip((fig1, fig2, fig3, fig4), TITLES), 1):
        export_pdf(draw(), f'fig{i}', title)
    diagram = ROOT / 'method-map.drawio'
    standalone, body = make_map(diagram)
    export_pdf(standalone, 'method-map', 'How should a buyer count completed work?')
    export_pdf(body, 'method-map-body', 'Measurement rules and observed results')
    compressor = zlib.compressobj(wbits=-15)
    data = compressor.compress(quote(diagram.read_text(), safe='').encode()) + compressor.flush()
    # Base64 is legal in the fragment and leaves no comment or macro characters in TeX.
    link = base64.b64encode(data).decode()
    (ROOT / 'diagram-link.tex').write_text(
        r'\newcommand{\openmap}{\href{https://app.diagrams.net/\#R' + link
        + '}{Open this diagram in diagrams.net}}\n')

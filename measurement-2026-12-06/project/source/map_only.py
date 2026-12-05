"""Regenerate only the method map (PDFs, drawio, diagrams.net link); leaves fig1-4 untouched."""
import base64, zlib
from urllib.parse import quote
from graphics import ROOT
from map import make_map
from export_figures import export_pdf
diagram = ROOT / 'method-map.drawio'
standalone, body = make_map(diagram)
export_pdf(standalone, 'method-map', 'How should a buyer count completed work?')
export_pdf(body, 'method-map-body', 'Measurement rules and observed results')
c = zlib.compressobj(wbits=-15)
data = c.compress(quote(diagram.read_text(), safe='').encode()) + c.flush()
link = base64.b64encode(data).decode()
(ROOT / 'diagram-link.tex').write_text(r'\newcommand{\openmap}{\href{https://app.diagrams.net/\#R' + link + '}{Open this diagram in diagrams.net}}\n')
print('map regenerated')

"""Embed the editable method map and photo notices in the standalone review PDF."""
import sys
from pathlib import Path
from pypdf import PdfReader, PdfWriter


if __name__ == '__main__':
    root = Path(__file__).resolve().parent.parent
    original, output = map(Path, sys.argv[1:3])
    writer = PdfWriter(clone_from=PdfReader(original))
    files = [root / 'method-map.drawio']
    files.extend(root / 'source/data/frames' / name for name in ('NOTICE.txt', 'LICENSE-2.0.txt'))
    for item in files:
        writer.add_attachment(item.name, item.read_bytes())
    writer.write(output)

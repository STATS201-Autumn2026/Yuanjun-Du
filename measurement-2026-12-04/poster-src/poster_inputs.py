"""Shared evidence and attribution for the A0 artwork."""
from pathlib import Path
import sys
from math import atan2, cos, sin
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent / 'project'
sys.path.insert(0, str(PROJECT / 'source'))
from graphics import Art, DATA, INK, BLUE, WHITE, GRID, MUT, ORANGE, PALE, width

GH='https://github.com/STATS201-Autumn2026/Yuanjun-Du'
GC='measurement-2026-12-04'
HF='https://huggingface.co/datasets/DKU-STATS201-Autumn2026/yuanjun-du-robot-metrics-pilot'
HC='4c1ef820c736ca9e9836a0458002deef1a17a46e'
SO='https://huggingface.co/datasets/ishneet/so101-pairwise-eval/tree/e4fceebd42a9c5fc6ae78f5a79745f732acea5bb'
TP='https://huggingface.co/datasets/wwqcleverghost/eval-v4-react_h32_k8_s4_takeover/tree/4ce05238da5ef87903d556a2e878d6372066f5b8'
HR='https://doi.org/10.1177/02783649211050677'
TITLE='When should a firm upgrade its robot software?'

def marked_frame(name, fx, fy, target, accent):
    """Point to the visible edge of the roll at the same coordinates as paper Figure 3."""
    image=Image.open(PROJECT/'source/data/frames'/name).convert('RGB')
    w,h=image.size
    end=(round(w*fx),round(h*fy))
    x,y=end
    d=ImageDraw.Draw(image)
    for color, width_px in [('white',12),(accent,6)]:
        for start in [(x-53,y-41),(x-23,y-5),(x-8,y-21)]:
            d.line((start,end),fill=color,width=width_px)
    target.mkdir(parents=True,exist_ok=True)
    dest=target/name
    image.save(dest,quality=96,subsampling=0)
    return dest

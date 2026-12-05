"""Vector artwork for print and editing. Coordinates use a top-left origin."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json, os, math, base64
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT=Path(__file__).resolve().parent.parent
DATA=json.loads((ROOT/'source/data/figure_values.json').read_text())
INK='#16232D'; MUT='#465763'; BLUE='#176079'; ORANGE='#A94927'; PALE='#E6EFF1'
GRID='#C6D1D3'; LIGHT='#F3F5F4'; WHITE='#FFFFFF'; SAND='#F8EEE7'
fontdir=Path(os.getenv('STATS_FONT_DIR','/System/Library/Fonts/Supplemental'))
fonts={'A':('Arial','Arial.ttf','Helvetica'),'B':('Arial','Arial Bold.ttf','Helvetica-Bold'),
       'G':('Georgia','Georgia.ttf','Times-Roman'),'GB':('Georgia','Georgia Bold.ttf','Times-Bold')}
F={}
for k,(_,file,backup) in fonts.items():
    if (fontdir/file).exists():
        F[k]='ST'+k;pdfmetrics.registerFont(TTFont(F[k],str(fontdir/file)))
    else:F[k]=backup

def width(t,n,f):return pdfmetrics.stringWidth(str(t),F[f],n)
def wrap(t,w,n,f):
    lines=[]
    for paragraph in t.split('\n'):
        line=''
        for word in paragraph.split():
            prop=(line+' '+word).strip()
            if line and width(prop,n,f)>w:
                lines.append(line);line=word
            else:line=prop
        lines.append(line)
    return lines

class Art:
    def __init__(self,w,h):self.w=w;self.h=h;self.items=[]
    def photograph(self,x,y,w,h,path):self.items.append(('photograph',(x,y,w,h,path)))
    def rect(self,x,y,w,h,fill=WHITE,edge=None,lw=1):self.items.append(('rect',(x,y,w,h,fill,edge,lw)))
    def line(self,x,y,x2,y2,c=GRID,lw=1):self.items.append(('line',(x,y,x2,y2,c,lw)))
    def circle(self,x,y,r,fill,edge=None,lw=1):self.items.append(('circle',(x,y,r,fill,edge,lw)))
    def poly(self,pts,fill,edge=None,lw=1):self.items.append(('poly',(pts,fill,edge,lw)))
    def text(self,x,y,t,n=11,f='A',c=INK,align='left',link=None):
        self.items.append(('text',(x,y,str(t),n,f,c,align,link)))
    def para(self,x,y,t,w,n=11,lead=15,f='A',c=INK):
        for line in wrap(t,w,n,f):self.text(x,y,line,n,f,c);y+=lead
        return y
    def add(self,art,x,y,s=1,name='Figure'):self.items.append(('group',(art,x,y,s,name)))
    def arrow(self,x,y,xx,yy):
        self.line(x,y,xx,yy,MUT,1.3);a=math.atan2(yy-y,xx-x)
        self.poly([(xx,yy),(xx-7*math.cos(a-.5),yy-7*math.sin(a-.5)),(xx-7*math.cos(a+.5),yy-7*math.sin(a+.5))],MUT)
    def pdf(self,cv,x=0,y=0,scale=1):
        cv.saveState();cv.translate(x,y);cv.scale(scale,scale)
        def paint(fill,edge,lw):
            if fill:cv.setFillColor(HexColor(fill))
            if edge:cv.setStrokeColor(HexColor(edge))
            cv.setLineWidth(lw)
        for kind,p in self.items:
            if kind=='group':
                child,xx,yy,s,_=p;child.pdf(cv,xx,-yy,s)
            elif kind=='photograph':
                xx,yy,w,h,file=p;cv.drawImage(str(file),xx,-yy-h,w,h)
            elif kind=='text':
                xx,yy,t,n,f,c,a,link=p
                l=width(t,n,f);xx-=l*{'left':0,'center':.5,'right':1}[a]
                cv.setFillColor(HexColor(c));cv.setFont(F[f],n);cv.drawString(xx,-yy,t)
                if link:cv.linkURL(link,(xx,-yy-2,xx+l,-yy+n),relative=1,thickness=0)
            elif kind=='line':
                x1,y1,x2,y2,c,lw=p;paint(None,c,lw);cv.line(x1,-y1,x2,-y2)
            elif kind in ('rect','circle'):
                *coords,fill,edge,lw=p;paint(fill,edge,lw)
                if kind=='rect':
                    a,b,w,h=coords;cv.rect(a,-b-h,w,h,fill=int(bool(fill)),stroke=int(bool(edge)))
                else:
                    a,b,r=coords;cv.circle(a,-b,r,fill=int(bool(fill)),stroke=int(bool(edge)))
            else:
                pts,fill,edge,lw=p;paint(fill,edge,lw);path=cv.beginPath()
                for i,(a,b) in enumerate(pts):(path.lineTo if i else path.moveTo)(a,-b)
                path.close();cv.drawPath(path,fill=int(bool(fill)),stroke=int(bool(edge)))
        cv.restoreState()
    def svg(self,out,title,phys=None):
        dim=phys or (str(self.w),str(self.h))
        root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width=dim[0],height=dim[1],viewBox=f'0 0 {self.w} {self.h}',role='img')
        ET.SubElement(root,'title').text=title
        def emit(scene,parent):
            def elem(tag,**kw):return ET.SubElement(parent,tag,{k.replace('_','-'):str(v) for k,v in kw.items()})
            for kind,p in scene.items:
                if kind=='group':
                    a,x,y,s,name=p;emit(a,elem('g',id=name,transform=f'translate({x} {y}) scale({s})'))
                elif kind=='photograph':
                    x,y,w,h,file=p;src='data:image/jpeg;base64,'+base64.b64encode(file.read_bytes()).decode();elem('image',x=x,y=y,width=w,height=h,href=src)
                elif kind=='text':
                    x,y,t,n,f,c,align,link=p
                    e=elem('text',x=x,y=y,font_family=fonts[f][0],font_size=n,font_weight=('bold' if f in ('B','GB') else 'normal'),fill=c,text_anchor={'left':'start','right':'end','center':'middle'}[align]);e.text=t
                elif kind=='line':
                    x,y,x2,y2,c,l=p;elem('line',x1=x,y1=y,x2=x2,y2=y2,stroke=c,stroke_width=l)
                else:
                    *coord,fill,edge,l=p;kw=dict(fill=fill or 'none',stroke=edge or 'none',stroke_width=l)
                    if kind=='rect':x,y,w,h=coord;elem('rect',x=x,y=y,width=w,height=h,**kw)
                    elif kind=='circle':x,y,r=coord;elem('circle',cx=x,cy=y,r=r,**kw)
                    else:elem('polygon',points=' '.join(f'{x},{y}' for x,y in coord[0]),**kw)
        emit(self,root);ET.indent(root);ET.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)


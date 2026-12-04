"""Export layout coordinates shared by the print poster and the editable slide."""
import json
from poster import poster
from graphics import width

def export(layout):
    def flatten(a,x,y,sc,section):
        for kind,p in a.items:
            if kind=='group':
                obj,xx,yy,s,name=p;yield from flatten(obj,x+sc*xx,y+sc*yy,sc*s,name)
            elif kind=='text':
                xx,yy,t,n,f,c,align,url=p;w=width(t,n,f)
                left=xx-{'left':0,'center':.5,'right':1}[align]*w
                yield dict(kind=kind,section=section,x=x+sc*left,y=y+sc*yy,text=t,size=n*sc,font=f,color=c,w=w*sc,url=url)
            elif kind=='line':
                x1,y1,x2,y2,c,lw=p;yield dict(kind=kind,section=section,x=x+x1*sc,y=y+y1*sc,x2=x+x2*sc,y2=y+y2*sc,color=c,lw=lw*sc)
            elif kind=='photograph':
                xx,yy,w,h,path=p;yield dict(kind=kind,section=section,x=x+xx*sc,y=y+yy*sc,w=w*sc,h=h*sc,filename=str(path))
            elif kind=='rect':
                xx,yy,w,h,fill,edge,lw=p;yield dict(kind=kind,section=section,x=x+xx*sc,y=y+yy*sc,w=w*sc,h=h*sc,color=fill)
    return list(flatten(layout,0,0,1,'Page'))
if __name__=='__main__':
    import sys
    from pathlib import Path
    Path(sys.argv[1]).write_text(json.dumps(export(poster())))

"""Draw the three within-study comparisons as both vector PDF art and editable XML."""
from xml.etree import ElementTree as ET
from graphics import Art, DATA, INK, BLUE, PALE, MUT, GRID, WHITE, ORANGE, LIGHT, width


def make_map(out):
    w, h = 680, 732
    OY = [0]
    art = Art(w, h)
    doc = ET.Element('mxfile', host='app.diagrams.net')
    diagram = ET.SubElement(doc, 'diagram', name='Measurement design', id='stats201-map')
    model = ET.SubElement(diagram, 'mxGraphModel', page='1', pageWidth=str(w), pageHeight=str(h), grid='0')
    root = ET.SubElement(model, 'root')
    ET.SubElement(root, 'mxCell', id='0')
    ET.SubElement(root, 'mxCell', id='1', parent='0')

    def box(name, x, y, dw, dh, style, value=''):
        cell = ET.SubElement(root, 'mxCell', id=name, value=value, style=style, vertex='1', parent='1')
        ET.SubElement(cell,'mxGeometry', x=str(x), y=str(y), width=str(dw), height=str(dh), **{'as':'geometry'})

    def rectangle(name, x, y, dw, dh, color):
        y = y + OY[0]
        art.rect(x,y,dw,dh,color)
        box(name,x,y,dw,dh,f'rounded=0;fillColor={color};strokeColor=none;')

    def label(name, x, y, text, size=13, bold=False, color=INK):
        y = y + OY[0]
        font = 'B' if bold else 'A'
        text = str(text)
        art.text(x,y,text,size,font,color)
        length = width(text,size,font)
        assert x+length<=w+1, (name, x+length)
        style=f'text;html=0;align=left;verticalAlign=middle;spacing=0;whiteSpace=nowrap;overflow=visible;strokeColor=none;fillColor=none;fontFamily=Arial;fontColor={color};fontSize={size};fontStyle={int(bold)};'
        box(name,x,y-size, length+3,size*1.22,style,text)

    def connector(name, x, y, end):
        y = y + OY[0]
        art.arrow(x,y,end,y)
        cell=ET.SubElement(root,'mxCell',id=name,edge='1',parent='1',style=f'endArrow=block;endFill=1;strokeWidth=1.3;strokeColor={MUT};')
        geom=ET.SubElement(cell,'mxGeometry',relative='1',**{'as':'geometry'})
        for position, xx in [('sourcePoint',x),('targetPoint',end)]:
            ET.SubElement(geom,'mxPoint',x=str(xx),y=str(y),**{'as':position})

    rectangle('paper',0,0,w,h,WHITE)
    rectangle('question-band',0,0,w,62,PALE)
    label('question',14,26,'How should a buyer count completed work?',22,True)
    label('setup',14,48,'Each row compares two readings of the same robot records.',13)
    # The paper supplies its own title. Keep a separate vector group for the diagram body.
    heading=art
    art=Art(w,h)
    # Research pipeline: question to revision, as the course template asks.
    steps=[('1  Question','Do shortcut counts measure','the human work correctly?'),('2  Data','Three physical robot studies,','records held fixed'),
           ('3  Method','Shortcut count vs full record','on the same units'),('4  Evaluation','Units that change class,','Wilson 95% intervals'),
           ('5  Evidence','7 → 41 pairs · 8 → 3 deliveries','2 of 24 people reverse'),('6  Revision','Blind human re-score;','paid recovery minutes')]
    cw, ch, gap, vgap = 200, 50, 20, 10
    for k,(t1,t2,t3) in enumerate(steps):
        r, c = divmod(k, 3)
        x = 12 + c*(cw+gap); y = 70 + r*(ch+vgap)
        rectangle(f'step-{k}',x,y,cw,ch,PALE)
        label(f'step-{k}-t',x+8,y+17,t1,14,True,BLUE)
        label(f'step-{k}-a',x+8,y+32,t2,12)
        label(f'step-{k}-b',x+8,y+46,t3,12)
        if c<2:
            connector(f'step-arrow-{k}',x+cw+3,y+ch/2,x+cw+gap-3)
    OY[0]=138
    label('measurement-heading',12,86,'RECORDS AND MEASUREMENT RULE',12,True,MUT)
    label('evidence-heading',378,86,'RESULT FROM THE SAME RECORDS',12,True,MUT)
    for i,y in enumerate((94,225,361,502)):
        rectangle('rule-'+str(i),0,y,w,.9,GRID)

    label('score-title',12,118,'SO-101  /  Task progress',17,True)
    label('score-unit',12,139,'90 pairs, matched on task and starting scene.')
    label('score-change',12,162,'Compare full credit alone with a rule that')
    label('score-change2',12,180,'also counts partial progress.')
    label('score-check',12,205,'Check each pair against its original scores.',12,False,MUT)
    connector('score-to-result',330,157,367)
    tasks=list(DATA['so']['tasks'].values())
    label('score-outcome',378,118,'Pairs with different scores',15,True)
    for j,(term,idx,color) in enumerate([('Full credit',1,MUT),('Three levels',2,BLUE)]):
        y=148+24*j; count=sum(task[idx] for task in tasks)
        label('score-rule-'+str(j),378,y,term,12)
        rectangle('pairs-'+str(j),465,y-8,count*3.3,8,color)
        label('pairs-count-'+str(j),472+count*3.3,y,count,14,True,color)
    label('score-bound',378,205,'Same leader in all three matchups.',12,False,MUT)

    label('tape-title',12,250,'Tape handover  /  Delivery',17,True)
    label('tape-unit',12,271,'10 episodes from recording set 1.')
    label('tape-change',12,294,'Check the final frame, then look for transfer,')
    label('tape-change2',12,312,'controlled release and stable placement.')
    label('tape-check',12,339,'An obscured outcome stays unresolved.',12,False,MUT)
    connector('tape-to-result',330,292,367)
    label('tape-outcome',378,250,'Roll on table in 8 of 10 final frames',14,True)
    classes={'Observed delivery':('D',BLUE),'Visible miss':('M',ORANGE),'Unresolved':('?',MUT)}
    episodes=sorted(DATA['tape'],key=lambda r:r['id'])
    for i,row in enumerate(episodes):
        x=378+i*28.5
        code,color=classes[row['sequence']]
        rectangle(f'episode-{i}',x,267,24,24,color)
        label(f'judgment-{i}',x+6,285,code,14,True,WHITE)
    label('tape-order',378,310,'Full sequence, in episode order (0–9)',12)
    label('tape-legend',378,339,'D  3 delivered     M  3 missed     ?  4 unresolved',12,True)

    label('time-title',12,386,'HARMONIC  /  Operator input',17,True)
    label('time-unit',12,408,'24 people used direct and assisted control.')
    label('time-change',12,431,'Sum active joystick seconds within each mode.')
    label('time-change2',12,449,'Divide by attempts, then by correct pickups.')
    label('time-check',12,476,'Include time spent on unsuccessful attempts.',12,False,MUT)
    connector('time-to-result',330,429,367)
    label('time-result',378,386,'Participant p113',15,True)
    label('time-label',378,409,'Seconds per',12,False,MUT)
    label('direct-label',520,409,'Direct',12,True,MUT)
    label('assist-label',600,409,'Assisted',12,True,BLUE)
    q=next(p for p in DATA['harmonic']['people'] if p['id']=='p113')
    for i,unit in enumerate(['attempt','correct pickup']):
        y=431+20*i
        label('unit-'+str(i),378,y,unit)
        label('direct-'+str(i),520,y,f"{q['direct'][i]:.2f}",14,True)
        label('assist-'+str(i),600,y,f"{q['assist'][i]:.2f}",14,True,BLUE)
    label('cohort',378,476,'2 of 24 people showed this reversal.',12,True)

    rectangle('next-band',0,512,w,80,LIGHT)
    label('next-title',12,536,'What a buyer would need next',17,True)
    label('validation',12,559,'Delivery labels',13,True,BLUE)
    label('validation-detail',125,559,'Have two people score the ten clips independently, with earlier labels hidden.',13)
    label('cost',12,580,'Buyer records',13,True,BLUE)
    label('cost-detail',125,580,'Match accepted jobs to paid recovery minutes and costs the firm could avoid.',13)
    ET.indent(doc)
    ET.ElementTree(doc).write(out,encoding='utf-8',xml_declaration=True)
    heading.add(art,0,0,1,'Measurement rules and results')
    body=Art(w,h-62)
    body.add(art,0,-62,1,'Measurement rules and results')
    return heading, body

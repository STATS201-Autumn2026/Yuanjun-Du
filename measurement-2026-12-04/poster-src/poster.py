"""Build the course exhibition poster at A0, using episode images and source counts."""
import csv
import os
from pathlib import Path
from collections import Counter
from fractions import Fraction
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas
from poster_inputs import (Art, DATA, HERE, PROJECT, TITLE, BLUE, MUT, WHITE, INK,
                           ORANGE, GRID, GH, GC, HF, HC, TP, SO, HR, marked_frame, width)

ROOT=Path(os.environ.get('STATS_POSTER_OUT',str(HERE.parent/'ready')))
ROOT.mkdir(parents=True,exist_ok=True)


def operator_chart(person):
    chart=Art(432,139)
    for i,label in enumerate(['Per attempt','Per correct pickup']):
        y=12+69*i
        chart.text(0,y,label,9.2,'B')
        for j,(key,term,color) in enumerate([('direct','Direct',MUT),('assist','Assisted',BLUE)]):
            value=person[key][i]
            yy=y+16+j*17
            chart.text(0,yy,term,7.8,'A',color)
            chart.rect(61,yy-6.5,value*4.7,7.5,color)
            chart.text(68+value*4.7,yy,f'{value:.2f}',8.8,'B',color)
    return chart


def progress_chart(tasks):
    chart=Art(432,48)
    for i,(term,index,color) in enumerate([('Full credit only',1,MUT),('Zero / partial / full',2,BLUE)]):
        y=13+24*i
        n=sum(t[index] for t in tasks)
        chart.text(0,y,term,8.7,'B')
        chart.rect(93,y-6.5,n*6.7,7.5,color)
        chart.text(100+n*6.7,y,str(n),9,'B',color)
    return chart


def poster():
    p=Art(1189,841)
    p.rect(0,0,1189,841,WHITE)
    p.text(38,24,'STATS 201   /   DUKE KUNSHAN UNIVERSITY',7.3,'B',MUT)
    p.text(1151,24,'RESEARCH EXHIBITION   ·   DECEMBER 2026',7.2,'B',MUT,'right')
    p.text(38,65,TITLE,31,'B')
    p.text(38,87,'Yuanjun Du',12,'B')
    p.text(115,87,'Measuring completed work and human input in three physical robot studies',11.3,'A',BLUE)
    p.text(38,103,'Submitted to STATS 201 Introduction to Machine Learning for Social Science, instructed by Prof. Luyao (Sunshine) Zhang, Duke Kunshan University.',6.5,'A',MUT)
    p.line(38,114,1151,114,INK,1.15)

    left,right=38,718
    p.text(left,142,'Did the robot deliver the roll?',19,'B')
    p.text(left,161,'Two final frames show a roll on the table. Watch how it got there.',9.9)
    p.text(left,182,'DURING RELEASE',7.9,'B',MUT)
    p.text(369,182,'FINAL FRAME',7.9,'B',MUT)
    cols=(left,369)
    frames=[
        (191,'Episode 0 · visible miss',ORANGE,
         [('e0-f744.jpg',.47,.69,'744   The roll falls from the gripper.'),
          ('e0-f949.jpg',.14,.88,'949   It comes to rest at the table edge.')]),
        (400,'Episode 5 · confirmed delivery',BLUE,
         [('e5-f901.jpg',.53,.64,'901   The gripper withdraws after placement.'),
          ('e5-f1202.jpg',.53,.62,'1202   The roll stays on the table.')])]
    for y,title,accent,pictures in frames:
        p.rect(left,y,3,12,accent)
        p.text(left+7,y+10,title,9.5,'B',accent)
        for x,(name,fx,fy,label) in zip(cols,pictures):
            img=marked_frame(name,fx,fy,ROOT.parent/'poster-work'/'marked',accent)
            p.photograph(x,y+18,313,176.0625,img)
            p.text(x,y+205,label,7.6,'B')
    with (PROJECT/'source/data/handover_episodes.csv').open(newline='') as file:
        episodes=list(csv.DictReader(file))
    judgments=Counter(row['delivery_judgment'] for row in episodes)
    takeover=sum(Fraction(int(row['takeover_frames']),int(row['fps'])) for row in episodes)
    confirmed=judgments['Observed delivery']; unresolved=judgments['Unresolved']
    total_possible=confirmed+unresolved
    p.text(left,626,f"Across ten episodes, {confirmed} were confirmed, {judgments['Visible miss']} missed, {unresolved} unresolved.",11.2,'B')
    p.text(left,644,f'The ten attempts used {float(takeover):.2f} s of human takeover in total.',8.8)
    p.text(left,660,f'If none of the four unresolved attempts succeeded, the total comes to {float(takeover/confirmed):.2f} s per delivery.',8.25)
    p.text(left,673,f'If all four succeeded, the total comes to {float(takeover/total_possible):.2f} s per delivery.',8.25)

    p.line(698,133,698,669,GRID,.75)
    p.text(right,142,'Less effort per pickup?',18.1,'B')
    p.text(right,161,'Active joystick seconds for participant p113 · HARMONIC [3]',8.8)
    person=next(row for row in DATA['harmonic']['people'] if row['id']=='p113')
    p.add(operator_chart(person),right,176,1,'Chart-operator')
    p.text(right,327,'This participant made five attempts in each mode.',9.7,'B')
    p.text(right,343,'Direct control yielded five correct pickups and assistance yielded one.',8.7)
    p.text(right,360,'Input from every attempt counts toward the time per correct pickup.',8.15)
    # Take the group comparison from each participant's paired outcomes.
    counts=Counter((q['assist'][0]<q['direct'][0],q['assist'][1]<q['direct'][1]) for q in DATA['harmonic']['people'])
    assert (counts[True,False],counts[True,True],counts[False,False])==(2,17,5)
    p.rect(right,375,433,62,'#E6EFF1')
    p.text(right+10,405,'2 of 24',18.5,'B',BLUE)
    p.text(right+84,396,'people used less input per attempt with assistance',8.6,'B')
    p.text(right+84,412,'but more input per correct pickup.',8.6,'B')

    p.text(right+10,429,f'Both measures fell for {counts[True,True]} people and rose for {counts[False,False]}.',8.2)
    p.line(right,452,1151,452,GRID,.8)
    p.text(right,481,'What does full credit hide?',16.4,'B')
    p.text(right,501,'SO-101 [1] · Pairs with different scores out of 90 matched pairs',8.55)
    p.add(progress_chart(list(DATA['so']['tasks'].values())),right,520,1,'Chart-task')
    p.text(right,592,'34 more pairs showed a difference.',11.7,'B')
    p.text(right,611,'In each of those pairs, one controller made partial progress',8.7)
    p.text(right,625,'and the other earned zero. The leader stayed the same',8.7)
    p.text(right,639,'in all three controller matchups. One operator assigned scores.',8.7)
    p.rect(0,688,1189,61,INK)
    p.text(left,712,'What should a buyer measure next?',13.5,'B',WHITE)
    p.text(left,733,'Have two independent readers check the handovers. Then link accepted jobs to paid recovery minutes and avoidable costs.',9.5,'A',WHITE)
    p.text(left,768,'Sources and image credits',8.2,'B')
    p.text(left,782,'[1] ishneet · SO-101 pairwise evaluation · e4fceebd42a9',6.7,'A',BLUE,link=SO)
    p.text(left,793,'[2] wwqcleverghost · Tape handover, set 1 · 4ce05238da5e · Apache 2.0',6.7,'A',BLUE,link=TP)
    p.text(left,804,'[3] Newman et al. · HARMONIC 1.0.0 · doi.org/10.1177/02783649211050677',6.7,'A',BLUE,link=HR)
    p.text(left,817,'Stills from [2] cropped and annotated. Episode-local frame numbers at 30 fps.',6.45,'A',MUT)
    p.text(left,829,'One retrospective AI reviewer scored the videos. Independent review is pending.',6.45,'A',MUT)
    p.text(659,768,'Course repositories · December measurement study',8.2,'B')
    p.text(659,781,GH,6.25,'A',BLUE,link=GH+'/tree/'+GC+'/measurement-2026-12-04')
    p.text(659,791,GC,5.8,'A',MUT)
    p.text(659,802,HF,6.1,'A',BLUE,link=HF+'/tree/'+HC+'/measurement-2026-12-04')
    p.text(659,812,HC,5.8,'A',MUT)
    p.text(659,823,'Y.D. framed the question. The instructor advised the measurement focus.',6.2,'A',MUT)
    p.text(659,833,'Codex assisted with analysis, video review, drafting and figures.',6.2,'A',MUT)
    p.svg(ROOT/'02_A0_Poster_Editable.svg',TITLE,('1189mm','841mm'))
    cv=Canvas(str(ROOT/'02_A0_Poster.pdf'),pagesize=(1189*mm,841*mm),invariant=True)
    cv.setAuthor('Yuanjun Du');cv.setTitle(TITLE)
    p.pdf(cv,0,841*mm,mm);cv.showPage();cv.save()
    return p

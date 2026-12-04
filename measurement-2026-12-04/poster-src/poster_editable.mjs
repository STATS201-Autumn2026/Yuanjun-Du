// Replace the content of the official local A0 poster master with the course results.
import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [master,layoutFile,valuesFile,workspace] = process.argv.slice(2);
const runtime=process.env.STATS_NODE_MODULES;
process.env.RUNTIME_NODE_MODULES=runtime;
const {PresentationFile,FileBlob}=await import(pathToFileURL(path.join(runtime,'@oai/artifact-tool/dist/artifact_tool.mjs')));
const skill=process.env.STATS_PRESENTATIONS_SKILL;
const {makeSpeakerNotesParagraphs,finalizePresentation,applyPresentationChartFont}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
const ppt=await PresentationFile.importPptx(await FileBlob.load(master));
const slide=ppt.slides.items[0];
const snap=await ppt.inspect({select:'$.slides[*].elements[*]',include:['id','kind','name','text']});
for (const el of snap.records) if(el.id) ppt.delete(el.id);
const elements=JSON.parse(await fs.readFile(layoutFile,'utf8'));
const data=JSON.parse(await fs.readFile(valuesFile,'utf8'));
const factor=96/25.4;
const none={fill:'none',style:'solid',width:0};
function position(x,y,w,h){return {left:x*factor,top:y*factor,width:w*factor,height:h*factor};}
for(const [i,e] of elements.entries()){
  if(e.section==='Chart-operator' || e.section==='Chart-task') continue;
  if(e.kind==='photograph'){
    const blob=new Uint8Array(await fs.readFile(e.filename));
    slide.images.add({name:path.basename(e.filename),blob,contentType:'image/jpeg',fit:'contain',position:position(e.x,e.y,e.w,e.h),alt:'Cropped head-camera frame '+path.basename(e.filename)+' with an arrow marking the tape roll.'});
  }else if(e.kind==='text'){
    const n=Math.round(e.size*72/25.4*2)/2;
    const w=Math.min(1186-e.x,Math.max(24,e.w*1.06+3));
    const shape=slide.shapes.add({name:e.text==='When should a firm upgrade its robot software?'?'Title':e.text.slice(0,95),geometry:'textbox',position:position(e.x,e.y-.92*e.size,w,e.size*1.5),fill:'none',line:none});
    shape.text=e.text;
    shape.text.style={typeface:'Arial',bold:e.font==='B'||e.font==='GB',fontSize:n+'pt',color:e.color,verticalAlignment:'top',insets:0,wrap:'none'};
  }else if(e.kind==='rect'){
    slide.shapes.add({name:e.section+' fill',geometry:'rect',position:position(e.x,e.y,e.w,e.h),fill:e.color,line:none});
  }else if(e.kind==='line'){
    const w=Math.abs(e.x2-e.x),h=Math.abs(e.y2-e.y);
    slide.shapes.add({name:'Section rule',geometry:'rect',position:position(Math.min(e.x,e.x2),Math.min(e.y,e.y2),w||e.lw,h||e.lw),fill:e.color,line:none});
  }
}
const muted='#465763',blue='#176079',font={fontFamily:'Arial',fontSize:28,fill:'#16232D'};
function chart(x,y,w,h,cats,series,max){
  const c=slide.charts.add('bar',{position:position(x,y,w,h),categories:cats,series,
    barOptions:{direction:'bar',grouping:'clustered',gapWidth:65},hasLegend:series.length>1,
    legend:{position:'bottom',textStyle:font},xAxis:{textStyle:font,majorGridlines:null},
    yAxis:{min:0,max,majorGridlines:null,visible:false},dataLabels:{showValue:true,position:'outEnd',textStyle:{...font,bold:true}},
    chartFill:'none',plotAreaFill:'none',chartLine:none,plotAreaLine:none});
  applyPresentationChartFont(c,{fontFamily:'Arial'});return c;
}
const q=data.harmonic.people.find(p=>p.id==='p113');
chart(716,173,435,142,['Per correct pickup','Per attempt'],[
  {name:'Direct',values:q.direct.slice().reverse().map(v=>Number(v.toFixed(2))),fill:muted},
  {name:'Assisted',values:q.assist.slice().reverse().map(v=>Number(v.toFixed(2))),fill:blue}],75);
const so=Object.values(data.so.tasks);
chart(716,515,435,60,['Zero / partial / full','Full credit only'],[{name:'Distinguished pairs',values:[2,1].map(i=>so.reduce((z,r)=>z+r[i],0)),fill:blue}],52);
slide.speakerNotes.text=makeSpeakerNotesParagraphs({
  cues:['0:00–0:30. Ask the audience how a buyer would recognize a completed job. Start with the two final frames of the tape roll and ask what those frames establish.',
  '0:30–1:30. Point to frame 744 in episode 0 and frame 901 in episode 5. The first roll drops; the second is placed. Across ten episodes one AI reviewer confirmed three deliveries, saw three misses and left four unresolved. The same 61.17 takeover seconds cover three to seven possible deliveries.',
  '1:30–2:40. On the right, compare p113 in the HARMONIC data. Both modes had five attempts. Assistance reduced time per attempt, but yielded one correct pickup versus five. Counting time spent on misses gives 62.79 seconds per correct pickup with assistance. Two of 24 people showed the reversal. Both measures fell for 17 and rose for five.',
  '2:40–3:25. In the separate SO-101 study, full credit distinguished seven of 90 pairs; three score bands distinguished 41. The same controller still led each matchup.',
  '3:25–4:00. Ask what the buyer would need to put a price on these measurements. Have two independent readers review the handovers, then link accepted jobs to paid recovery minutes and actual avoidable costs.'],
  sources:['SO-101, original scoring file, e4fceebd42a9. https://huggingface.co/datasets/ishneet/so101-pairwise-eval',
  'Tape handover set 1, 4ce05238da5e. https://huggingface.co/datasets/wwqcleverghost/eval-v4-react_h32_k8_s4_takeover',
  'Newman et al., HARMONIC 1.0.0. https://doi.org/10.1177/02783649211050677']});
const raw=path.join(workspace,'candidate.pptx');
await(await PresentationFile.exportPptx(ppt)).save(raw);
const preview=await ppt.export({slide,format:'png',scale:.42});await fs.writeFile(path.join(workspace,'editable-preview.png'),new Uint8Array(await preview.arrayBuffer()));
const outputDir=path.join(workspace,'output');
await fs.mkdir(outputDir,{recursive:true});
await finalizePresentation({workspaceDir:workspace,candidatePath:raw,finalPath:path.join(outputDir,'validated.pptx'),
 pythonExecutable:process.env.STATS_PYTHON,integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),sourcePresentationPath:master,
 layoutArgs:['--expected-slide-size-emu','42804000,30276000','--cover-role','explicit_hybrid','--allow-cover-chart'],explicitTotalSlideCount:1,coverExhibitRequestQuote:'然后海报也是要很全面。',fontPolicy:{basis:'design',families:['Arial']},
 requiredNativeChartOwnerSlides:[1],materializeLiteralChartWorkbooks:true,chartSources:{"ppt/slides/charts/chart1.xml": "HARMONIC 1.0.0; p113; active joystick seconds per attempt and per correct pickup, direct and assisted control. https://doi.org/10.1177/02783649211050677", "ppt/slides/charts/chart2.xml": "SO-101 revision e4fceebd42a9; count of matched pairs distinguished under each rule, out of 90 pairs."},verifyArtifactToolImport:true,
 receiptPath:path.join(workspace,'validation.json')});

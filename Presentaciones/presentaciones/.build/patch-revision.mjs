import fs from 'node:fs/promises';
const dir='Presentaciones/presentaciones/.build/';
let s=await fs.readFile(dir+'diagramas.mjs','utf8');
const tex=await fs.readFile('Presentaciones/Suarez-Chunchi-Actividades/bare_jrnl.tex','utf8');
const general=tex.match(/\\subsection\{\\textbf\{Objetivo general\}\}\s*([^\n]+)/)[1].replace(/\\\\\s*$/,'').trim();
const objectives=[...tex.matchAll(/^\\item ([^\n]+)/gm)].map(m=>m[1].replace(/\\\\\s*$/,'').trim());
const acts=[...tex.matchAll(/^\\item\[(\d\.\d)\] ([^\n]+)/gm)].map(m=>({id:m[1],text:m[2].replace(/\\\\\s*$/,'').trim()}));
if(objectives.length!==4||acts.length!==12)throw Error('Unexpected counts');
s=s.replace("const titles=",`const literalGeneral=${JSON.stringify(general)};\nconst literalObjectives=${JSON.stringify(objectives)};\nconst activities=${JSON.stringify(acts)};\nconst activityTitles=['Actividades · Implementación','Actividades · Datos y escenarios','Actividades · Evaluación','Actividades · Análisis'];\nfunction activityContent(s,g){for(let r=0;r<3;r++){const a=activities[g*3+r];text(s,a.id,65,175+r*155,100,50,33,true,C.blue);text(s,a.text,180,175+r*155,1010,130,29,false,C.ink);}}\nconst titles=`);
s=s.replace("'Objetivos','Delimitaciones'","'Objetivo general','Delimitaciones'");
s=s.replace("'Actividades y entregables','Evaluación de riesgos'","'Actividades · Implementación','Evaluación de riesgos'");
s=s.replace("String(i+1).padStart(2,'0'),1170","String(p.slides.items.length).padStart(2,'0'),1170");
s=s.replace(/ if\(i===2\)\{[^\n]+\}/,` if(i===2){text(s,literalGeneral,75,240,1120,280,40,true,C.navy);s.speakerNotes.text=literalGeneral+'\\nFuente: objetivo general del informe.';}`);
s=s.replace('Transmisión física y SDR\\n\\nModulación y propagación\\n\\nComparación CNN–Transformers','Transmisión física y SDR\\n\\nComparación CNN–Transformers');
s=s.replace(/ if\(i===10\)\{[^\n]+\}/,` if(i===10){activityContent(s,0);s.speakerNotes.text=activities.slice(0,3).map(a=>a.id+' '+a.text).join('\\n')+'\\nFuente: sección Actividades y entregables del informe.';}`);
s=s.replace('`preview-${String(i+1).padStart(2,\'0\')}.html`','`revision-${String(p.slides.items.length).padStart(2,\'0\')}.html`');
const extra=`
 if(i===2||i===10){
 const groups=i===2?[null]:[1,2,3];
 for(const group of groups){const extraSlide=p.slides.add();extraSlide.background.fill=C.white;html=[];
 text(extraSlide,group===null?'Objetivos específicos':activityTitles[group],60,44,1150,70,44,true,C.navy);
 text(extraSlide,String(p.slides.items.length).padStart(2,'0'),1170,674,50,25,17,false,C.muted);
 if(group===null){literalObjectives.forEach((o,k)=>{text(extraSlide,String(k+1).padStart(2,'0'),65,156+k*123,85,45,30,true,C.blue);text(extraSlide,o,165,156+k*123,1050,115,27);});extraSlide.speakerNotes.text=literalObjectives.join('\\n')+'\\nFuente: objetivos específicos del informe.';}
 else{activityContent(extraSlide,group);extraSlide.speakerNotes.text=activities.slice(group*3,group*3+3).map(a=>a.id+' '+a.text).join('\\n')+'\\nFuente: actividades del informe.';}
 await fs.writeFile(path.join(build,'revision-'+String(p.slides.items.length).padStart(2,'0')+'.html'),'<!doctype html><meta charset="utf-8"><style>body{margin:0;width:1280px;height:720px;overflow:hidden;font-family:Arial;background:white}*{box-sizing:border-box}</style>'+html.join(''));
 }
 }
`;
s=s.replace(" console.log('Built',i+1);",extra+" console.log('Built',p.slides.items.length);");
s=s.replace('diagramas-candidate.pptx','revision-candidate.pptx').replace('output/Defensa_anteproyecto.pptx','output/Defensa_anteproyecto_actualizada.pptx').replace("'--require-native-table-slide','12'","'--require-native-table-slide','16'").replace('explicitTotalSlideCount:16','explicitTotalSlideCount:20').replace('requiredNativeTableOwnerSlides:[12]','requiredNativeTableOwnerSlides:[16]').replace('diagramas-validation.json','revision-validation.json');
await fs.writeFile(dir+'revision.mjs',s);
await fs.writeFile(dir+'expected-text.json',JSON.stringify({general,objectives,activities:acts},null,2));

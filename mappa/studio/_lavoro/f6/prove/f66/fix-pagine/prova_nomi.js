const fs=require('fs');
const src=fs.readFileSync('/data/claude/ultima6/mappa/web/assets/manuale.js','utf8');
const pick=n=>{const i=src.indexOf('  function '+n+'(');let d=0,j=src.indexOf('{',i);for(let k=j;k<src.length;k++){if(src[k]=='{')d++;if(src[k]=='}'){d--;if(!d)return src.slice(i,k+1);}}};
eval(pick('reNomi')+pick('senzaNomi'));
const d=JSON.parse(fs.readFileSync('/data/claude/ultima6/mappa/web/dati/botteghe.json','utf8'));
const tutti=['Tiberius','Tara','Tobatha','Stephanie','Sasha','Dargoth','Dezana','Loubet','Gherick'];
for(const a of d.assenti){
  const breve=a.testo.replace(/\s*\([^()]*\)/g,'').replace(/\s+([.,;:!?])/g,'$1').trim();
  console.log('== '+a.cosa+'\n tutto  : '+a.testo+'\n breve  : '+breve+'\n breve0 : '+senzaNomi(breve,tutti)+'\n intero0: '+senzaNomi(a.testo,tutti));
}
for(const k in d.insegne) if(d.insegne[k].descrizione) { const s=senzaNomi(d.insegne[k].descrizione,tutti); if(s!==d.insegne[k].descrizione) console.log('insegna',k,s); }
console.log(senzaNomi("Prima frase con Tara. Seconda: libera; terza con Loubet.", tutti));
console.log(senzaNomi("Taranto e Tarabas non sono Tara", ['Tara']));
console.log(JSON.stringify(senzaNomi("Taranto e Tarabas", ['Tara'])), JSON.stringify(senzaNomi("Le'nard vende; Sasha no.", ["Le'nard"])), JSON.stringify(senzaNomi("Dal Dr Cat: niente.", ["Dr Cat"])));

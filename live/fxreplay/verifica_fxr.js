// Verificacao do lucid731.fxr.js fora do FX Replay: node verifica_fxr.js lucid731.fxr.js velas.csv (ms,open,high,low,close) saida.json
// 2026-12-06: 1m de 06-2024 a 12-2026 -> 486/486 entradas iguais as da #731 (as 14 que faltam sao o aquecimento do ATR).
const fs=require('fs');
const src=fs.readFileSync(process.argv[2],'utf8').replace('var S = null;','');
const rows=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(l=>l.split(',').map(Number));
global.S=null; const boxes=[]; let i=0;
const ser=(k)=>(n)=>{const j=i-n; return j>=0?rows[j][k]:NaN;};
const ctx={indicator(){},input:{float:(t,d)=>d,int:(t,d)=>d,bool:(t,d)=>d},plot(){},
 rectangle:{create:(a,b,c,d,o)=>boxes.push({t0:a,t1:c,p1:b,p2:d,o})},
 time:ser(0),open:ser(1),high:ser(2),low:ser(3),close:ser(4)};
const fn=new Function(...Object.keys(ctx),src);
for(i=0;i<rows.length;i++) fn(...Object.values(ctx));
// so as caixas de SL (tem texto)
const tr=boxes.filter(b=>b.o.text).map(b=>({t:b.t0/1000,txt:b.o.text}));
fs.writeFileSync(process.argv[4],JSON.stringify(tr));
console.log('trades',tr.length);

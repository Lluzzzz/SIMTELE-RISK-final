'use strict';
const assert=require('node:assert/strict'),s=require('./integracion.js');let count=0;function test(n,f){f();count++;console.log('OK',n)};
const examples=[
 [{v0:6,a:1.2,tr:.8,k:0,n:48},{v0:4,a:.8,tr:.3,k:.15,n:80},{v0:5,a:1,tr:.5,k:1e-20,n:32}],
 [{q:2,D0:.12,alpha:.007,beta:.0002,umbral:.65},{q:.02,D0:.03,alpha:.005,beta:.00015,umbral:.4}],
 [{m:600,c:300,k:2400,F:250,w:1.7,x0:.15,v0:-.03,T:9,n:96},{m:350,c:180,k:1000,F:150,w:1.5,x0:-.05,v0:.02,T:6,n:64}],
 [{n:6,noise:.015,cluster:1.3},{n:12,noise:.005,cluster:2}]];
for(let id=0;id<4;id++)for(let p of examples[id])test(`Caso ${id+1}: ${JSON.stringify(p)}`,()=>{let d=s.run(id,0,p,1e-8,1500);assert.deepEqual(d.params,p);assert(d.runs.every(r=>Number.isFinite(r.value)&&Number.isFinite(r.abs)));if(id===0&&p.k===0)assert(Math.abs(d.info.distancia_total_m-(p.v0*p.tr+p.v0**2/(2*p.a)))<1e-10);if(id===0&&p.k===1e-20)assert(Math.abs(d.info.distancia_frenado_m-12.5)<1e-10);if(id===1){let t=d.info.dias_al_umbral;assert(Math.abs(p.D0+p.alpha*t+p.beta*t*t-p.umbral)<1e-10)}if(id===3)assert(d.runs.every(r=>r.value>=0));});
for(let [id,k,v] of [[0,'a',0],[0,'n',3],[1,'q',0],[1,'umbral',0],[2,'m',0],[2,'c',100000],[3,'n',2],[3,'noise',-1]])test(`Rechazo: caso ${id+1}, ${k}=${v}`,()=>assert.throws(()=>s.run(id,0,{...s.presets[id][0],[k]:v})));test('Tolerancia y máximo de iteraciones inválidos',()=>{assert.throws(()=>s.run(0,0,null,0,1000));assert.throws(()=>s.run(0,0,null,1e-10,0))});console.log(`${count} pruebas adicionales aprobadas`);

'use strict';const assert=require('node:assert/strict'),S=require('./integracion.js'),A=require('./auditoria-numerica.js');let checks=0;
for(let id of [0,2])for(let j=0;j<3;j++){const d=S.run(id,j),r=A.convergence(d);assert.equal(r.length,15);assert.deepEqual(r.filter(x=>x.method==='Romberg').map(x=>x.levels),[5,7,9]);assert.deepEqual(r.filter(x=>x.method==='Romberg').map(x=>x.grid),[16,64,256]);assert(r.every(x=>Number.isFinite(x.error)&&x.error>=0));assert(A.stability(d).every(x=>Number.isFinite(x.amp)));checks++;}
const d=S.run(2,0,{...S.presets[2][0],n:2});assert(A.stability(d).every(x=>!x.stable));checks++;
assert.throws(()=>S.run(0,0,null,1e-10,1000,20));checks++;
const test=S.run(0,2);const rows=A.convergence(test);assert(rows.filter(x=>x.method==='RK4').at(-1).error<rows.filter(x=>x.method==='RK4')[0].error);checks++;
console.log(checks+' pruebas de diagnóstico aprobadas');
const evidence=[0,2].flatMap(id=>[0,1,2].map(s=>{const d=S.run(id,s);return {id,scenario:s,name:d.name,label:d.label,stability:A.stability(d),refinement:A.convergence(d)};}));require('fs').writeFileSync('auditoria_refinamiento.json',JSON.stringify(evidence,null,2));

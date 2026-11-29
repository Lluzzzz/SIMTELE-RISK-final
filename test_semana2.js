'use strict';
const assert=require('node:assert/strict'),s=require('./integracion.js');
let count=0;function test(name,f){f();count++;console.log('OK',name)}
for(let i=0;i<4;i++)for(let j=0;j<3;j++)test(`Caso ${i+1}, escenario ${j+1}, finitud y reproducibilidad`,()=>{let d=s.run(i,j);assert.deepEqual(d,s.run(i,j));assert(d.runs.every(r=>Number.isFinite(r.value)&&r.rows.length&&r.rows.every(a=>Number.isFinite(a.abs))));});
test('Frenado constante: referencia 5 s, 12.5 m, 15 m',()=>{let d=s.run(0,0);assert.equal(d.info.tiempo_frenado_s,5);assert.equal(d.info.distancia_frenado_m,12.5);assert.equal(d.info.distancia_total_m,15);assert(d.runs.every(r=>r.abs<1e-8));});
test('Raíces deterioro: sustitución y positividad',()=>{for(let j=0;j<3;j++){let d=s.run(1,j),p=d.params;for(let r of d.runs.filter(r=>r.group==='Raíces')){assert(r.value>0);assert(Math.abs(p.D0+p.alpha*r.value+p.beta*r.value*r.value-p.umbral)<1e-9);}}});
test('LU y GC; límites esperados de iterativos',()=>{let d=s.run(1,2);assert(!d.runs[0].converged&&!d.runs[1].converged);assert(d.runs[2].converged&&d.runs[3].converged);assert(d.info.condicion>1e6);});
test('RK4 mejora RK2 y refinamiento de referencia',()=>{for(let j=0;j<3;j++){let d=s.run(2,j);assert(d.runs[1].abs<d.runs[0].abs);assert(d.info.control_referencia<1e-8);}});
test('Lagrange y Newton coinciden; nodos excluidos',()=>{let d=s.run(3,0);assert(Math.abs(d.runs[0].value-d.runs[1].value)<1e-12);assert(d.runs[0].rows.every(r=>d.info.xs.every(x=>Math.abs(x-r.t)>1e-12)));});
test('Nodos agrupados amplifican ruido',()=>{let d=s.run(3,2);assert(d.sensitivity.byMethod.Lagrange>1000);assert(d.runs[2].value<d.runs[0].value);});
test('Validaciones de entrada',()=>{assert.throws(()=>s.run(0,0,{...s.presets[0][0],a:0}));assert.throws(()=>s.run(2,0,{...s.presets[2][0],n:3}));assert.throws(()=>s.run(3,0,{...s.presets[3][0],n:1}));});
console.log(`${count} pruebas aprobadas`);

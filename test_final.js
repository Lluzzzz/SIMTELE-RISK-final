'use strict';const assert=require('node:assert/strict'),S=require('./integracion.js'),L=require('./laboratorio-final.js');let count=0;function test(name,fn){fn();count++;console.log('OK '+name)}
const A=[[4,-1,0,0],[-1,4,-1,0],[0,-1,4,-1],[0,0,-1,4]],b=[2,4,6,13];
test('SPD editable, cinco referencias y residuo',()=>{let d=L.matrix(A,b);assert(d.runs.every(r=>r.ok));assert(d.runs.every(r=>r.rows.at(-1).error<1e-8));});
test('Vector nulo: sin división entre cero',()=>{let d=L.matrix(A,[0,0,0,0]);assert(d.runs.every(r=>r.ok&&r.rows[0].rel===null));});
test('Matriz singular rechazada',()=>assert.throws(()=>L.matrix(Array.from({length:4},()=>[1,1,1,1]),b)));
test('Matriz no simétrica rechazada',()=>assert.throws(()=>L.matrix([[4,2,0,0],...A.slice(1)],b)));
test('Matriz indefinida rechazada',()=>assert.throws(()=>L.matrix([[-1,0,0,0],...A.slice(1)],b)));
test('Registros propios: función lineal exacta',()=>{let d=L.samples('t,y\n0,0\n1,2\n2,4\n3,6\n4,8\n5,10','2,4');assert(d.runs.every(r=>r.rmse<1e-10));});
test('Nodos duplicados rechazados',()=>assert.throws(()=>L.samples('0,0\n1,2\n1,3\n2,4\n3,6','2')));
test('No ocultar extremos',()=>assert.throws(()=>L.samples('0,0\n1,2\n2,4\n3,6\n4,8','1')));
for(let i of [0,2])for(let j of [0,1,2])test(`Refinamiento caso ${i+1}, escenario ${j+1}`,()=>{let r=L.refine(S.run(i,j));assert.equal(r.length,15);assert(r.every(v=>Number.isFinite(v.error)));});
console.log(`${count} pruebas finales aprobadas`);

const assert=require('node:assert/strict');const {experiment}=require('./motor-web.js');
const expected=[[1,47,24,3],[.1,359,180,3],[1e-6,1000,1000,5]];
for(const [q,j,g,c] of expected){const d=experiment(q);assert.equal(d.runs.Jacobi.history.at(-1).k,j);assert.equal(d.runs['Gauss-Seidel'].history.at(-1).k,g);assert.equal(d.runs['Gradiente conjugado'].history.at(-1).k,c);for(const [name,r] of Object.entries(d.runs)){assert.equal(r.converged,!(q===1e-6&&['Jacobi','Gauss-Seidel'].includes(name)));assert.equal(r.history.every(row=>row.x.every(Number.isFinite)),true);assert.equal(r.converged,r.history.at(-1).residual_rel<=d.tol);}assert.ok(Math.abs(d.perturbed[0]-(d.ref[0]+1e-5/q))<1e-6);assert.ok(d.rho_j<1&&d.rho_g<1);}
for(const args of [[0],[1,0],[1,1e-10,0],[1,1e-10,1.5]])assert.throws(()=>experiment(...args));
console.log('Tres escenarios y validación de entradas: OK');

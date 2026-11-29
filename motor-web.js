/* SIMTELE-RISK: calibración lineal de cuatro componentes. */
(function(root){
'use strict';
const ref=[.8,.75,.7,.65], methods=['Jacobi','Gauss-Seidel','LU','Gradiente conjugado','Referencia'];
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0), norm=a=>Math.hypot(...a), sub=(a,b)=>a.map((v,i)=>v-b[i]), mv=(A,x)=>A.map(r=>dot(r,x)), zeros=()=>Array(4).fill(0), eye=()=>Array.from({length:4},(_,i)=>Array.from({length:4},(_,j)=>+(i===j)));
function lu(A,b){
 const U=A.map(r=>r.slice()), L=eye(), P=eye();
 for(let k=0;k<3;k++){
  let p=k;for(let i=k+1;i<4;i++)if(Math.abs(U[i][k])>Math.abs(U[p][k]))p=i;
  if(!U[p][k])throw Error('Matriz singular');
  [U[k],U[p]]=[U[p],U[k]];[P[k],P[p]]=[P[p],P[k]];
  for(let j=0;j<k;j++)[L[k][j],L[p][j]]=[L[p][j],L[k][j]];
  for(let i=k+1;i<4;i++){L[i][k]=U[i][k]/U[k][k];for(let j=k;j<4;j++)U[i][j]-=L[i][k]*U[k][j];}
 }
 const pb=mv(P,b),y=zeros(),x=zeros();
 for(let i=0;i<4;i++)y[i]=pb[i]-dot(L[i].slice(0,i),y.slice(0,i));
 for(let i=3;i>=0;i--){if(!U[i][i])throw Error('Matriz singular');x[i]=(y[i]-dot(U[i].slice(i+1),x.slice(i+1)))/U[i][i];}
 return {x,L,U,P,y};
}
// Referencia independiente: eliminación tridiagonal de Thomas.
function thomas(A,b){const d=A.map((r,i)=>r[i]),y=b.slice(),x=zeros();for(let i=1;i<4;i++){const f=A[i][i-1]/d[i-1];d[i]-=f*A[i-1][i];y[i]-=f*y[i-1];}x[3]=y[3]/d[3];for(let i=2;i>=0;i--)x[i]=(y[i]-A[i][i+1]*x[i+1])/d[i];return x;}
function solve(A,b,method,tol,maxIter){let x=zeros(),history=[],status='límite de iteraciones';const nb=norm(b),nr=norm(ref);
 function record(k,delta=null){const error_abs=norm(sub(x,ref)),residual=norm(sub(b,mv(A,x)));history.push({k,x:x.slice(),delta,error_abs,error_rel:error_abs/nr,error_pct:100*error_abs/nr,residual,residual_rel:residual/nb});return residual<=tol*nb;}
 if(record(0))return {history,converged:true,status:'residuo satisfecho'};
 if(method==='LU'||method==='Referencia'){let extra={};if(method==='LU'){const result=lu(A,b);x=result.x;const {L,U,P,y}=result;extra={L,U,P,y};}else{x=thomas(A,b);}const ok=record(1,norm(x));return {history,converged:ok,status:ok?(method==='LU'?'solución directa':'solución directa independiente'):'residuo fuera de tolerancia',...extra};}
 let r=b.slice(),p=r.slice(),rr=dot(r,r);
 for(let k=1;k<=maxIter;k++){const old=x.slice();if(method==='Jacobi'){x=A.map((row,i)=>(b[i]-row.reduce((s,a,j)=>s+(i===j?0:a*old[j]),0))/row[i]);}else if(method==='Gauss-Seidel'){for(let i=0;i<4;i++)x[i]=(b[i]-A[i].reduce((s,a,j)=>s+(i===j?0:a*(j<i?x[j]:old[j])),0))/A[i][i];}else{const Ap=mv(A,p),den=dot(p,Ap);if(!(den>0)||!Number.isFinite(den)){status='ruptura numérica';break;}const alpha=rr/den;x=x.map((v,i)=>v+alpha*p[i]);r=r.map((v,i)=>v-alpha*Ap[i]);const next=dot(r,r);if(rr>0)p=r.map((v,i)=>v+next/rr*p[i]);rr=next;}
 if(!x.every(Number.isFinite)){status='valor no finito';break;}if(record(k,norm(sub(x,old))))return {history,converged:true,status:'residuo satisfecho'};
 }return {history,converged:false,status};}
function experiment(q,tol=1e-10,max_iter=1000){
 if(!Number.isFinite(q)||q<1e-8||q>1e4)throw Error('q debe estar entre 1e-8 y 1e4');if(!Number.isFinite(tol)||!(tol>0&&tol<1)||!Number.isInteger(max_iter)||max_iter<1||max_iter>10000)throw Error('Tolerancia o máximo inválidos');
 const A=[[1+q,-1,0,0],[-1,2+q,-1,0],[0,-1,2+q,-1],[0,0,-1,1+q]],b=mv(A,ref),db=Array(4).fill(1e-5),perturbed=thomas(A,b.map((v,i)=>v+db[i])),relb=norm(db)/norm(b),relx=norm(sub(perturbed,ref))/norm(ref);
 // Jacobi es similar a una tridiagonal simétrica con diagonales nulas.
 // Su mayor autovalor en módulo se obtiene del bloque bipartito 2 × 2.
 const a=1/Math.sqrt((1+q)*(2+q)),c=1/(2+q),rho_j=(Math.sqrt(c*c+4*a*a)+c)/2;
 // Para esta cadena tridiagonal consistentemente ordenada, rho(GS)=rho(J)^2.
 const eig=[q,q+2-Math.SQRT2,q+2,q+2+Math.SQRT2];
 return {q,tol,max_iter,A,b,ref:ref.slice(),cond:eig[3]/q,eig,rho_j,rho_g:rho_j*rho_j,relb,relx,amplification:relx/relb,perturbed,runs:Object.fromEntries(methods.map(m=>[m,solve(A,b,m,tol,max_iter)]))};
}
root.Simtele={experiment};if(typeof module!=='undefined')module.exports=root.Simtele;
})(globalThis);

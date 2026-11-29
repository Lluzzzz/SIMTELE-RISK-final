import numpy as np

XREF=np.array([.8,.75,.7,.65])
SCENARIOS={'NORMAL':1.,'ESTRÉS':.1,'MAL CONDICIONADO':1e-6}
METHODS=('Jacobi','Gauss-Seidel','LU','Gradiente conjugado','Referencia')

def problem(q):
    if not np.isfinite(q) or not 1e-8 <= q <= 1e4: raise ValueError('q debe estar entre 1e-8 y 1e4 para este experimento')
    L=np.array([[1,-1,0,0],[-1,2,-1,0],[0,-1,2,-1],[0,0,-1,1]],float)
    A=L+q*np.eye(4); return A,A@XREF

def metrics(A,b,x,ref):
    ea=float(np.linalg.norm(x-ref)); den=float(np.linalg.norm(ref)); rb=float(np.linalg.norm(b)); r=float(np.linalg.norm(b-A@x))
    return dict(error_abs=ea,error_rel=ea/den if den else None,error_pct=100*ea/den if den else None,residual=r,residual_rel=r/rb if rb else None)

def solve(A,b,method,ref,tol=1e-10,max_iter=1000):
    A=np.asarray(A,float); b=np.asarray(b,float); ref=np.asarray(ref,float)
    if A.shape!=(4,4) or b.shape!=(4,) or ref.shape!=(4,) or not np.isfinite(A).all() or not np.isfinite(b).all() or not np.isfinite(ref).all(): raise ValueError('Sistema finito de 4 × 4 requerido')
    if not 0<tol<1 or not isinstance(max_iter,(int,np.integer)) or not 1<=max_iter<=10000: raise ValueError('Tolerancia o máximo inválidos')
    if method not in METHODS: raise ValueError('Método desconocido')
    x=np.zeros(4); history=[]; status='límite de iteraciones'; threshold=tol*(np.linalg.norm(b) or 1)
    def record(k,x,delta=None):
        row=dict(k=k,x=x.tolist(),delta=delta,**metrics(A,b,x,ref)); history.append(row); return bool(row['residual']<=threshold)
    if record(0,x): return dict(history=history,converged=True,status='residuo satisfecho')
    if method=='LU':
        # Eliminación con pivoteo parcial: PA=LU.
        U=A.copy(); L=np.eye(4); P=np.eye(4)
        for k in range(3):
            p=k+np.argmax(abs(U[k:,k]));
            if U[p,k]==0: raise ValueError('Matriz singular')
            U[[k,p]]=U[[p,k]]; P[[k,p]]=P[[p,k]]; L[[k,p],:k]=L[[p,k],:k]
            for i in range(k+1,4):
                L[i,k]=U[i,k]/U[k,k]; U[i,k:]-=L[i,k]*U[k,k:]
        y=np.zeros(4); pb=P@b
        for i in range(4): y[i]=pb[i]-L[i,:i]@y[:i]
        for i in range(3,-1,-1):
            if U[i,i]==0: raise ValueError('Matriz singular')
            x[i]=(y[i]-U[i,i+1:]@x[i+1:])/U[i,i]
        ok=record(1,x,float(np.linalg.norm(x))); return dict(history=history,converged=ok,status='solución directa' if ok else 'residuo fuera de tolerancia',L=L.tolist(),U=U.tolist(),P=P.tolist(),y=y.tolist())
    if method=='Referencia':
        x=np.linalg.solve(A,b); ok=record(1,x,float(np.linalg.norm(x))); return dict(history=history,converged=ok,status='solución directa independiente' if ok else 'residuo fuera de tolerancia')
    if method=='Gradiente conjugado':
        if not np.allclose(A,A.T,rtol=1e-12,atol=1e-14) or np.linalg.eigvalsh(A).min()<=0: raise ValueError('Gradiente conjugado requiere SPD')
        r=b-A@x; p=r.copy(); rr=r@r
    else:
        if np.any(np.diag(A)==0): raise ValueError('Diagonal nula')
    for k in range(1,max_iter+1):
        old=x.copy()
        if method=='Jacobi': x=(b-(A-np.diag(np.diag(A)))@old)/np.diag(A)
        elif method=='Gauss-Seidel':
            for i in range(4): x[i]=(b[i]-A[i,:i]@x[:i]-A[i,i+1:]@old[i+1:])/A[i,i]
        else:
            den=p@A@p
            if den<=0 or not np.isfinite(den): status='ruptura numérica'; break
            alpha=rr/den; x=x+alpha*p; r=r-alpha*(A@p); rr_new=r@r
            if rr>0: p=r+(rr_new/rr)*p
            rr=rr_new
        if not np.isfinite(x).all(): status='valor no finito'; break
        if record(k,x,float(np.linalg.norm(x-old))): return dict(history=history,converged=True,status='residuo satisfecho')
    return dict(history=history,converged=False,status=status)

def experiment(q,tol=1e-10,max_iter=1000):
    A,b=problem(q); db=np.ones(4)*1e-5; xp=np.linalg.solve(A,b+db); relb=np.linalg.norm(db)/np.linalg.norm(b); relx=np.linalg.norm(xp-XREF)/np.linalg.norm(XREF)
    D=np.diag(np.diag(A)); TJ=np.eye(4)-np.linalg.solve(D,A); TG=np.eye(4)-np.linalg.solve(np.tril(A),A)
    return dict(q=q,tol=tol,max_iter=max_iter,A=A.tolist(),b=b.tolist(),ref=XREF.tolist(),cond=float(np.linalg.cond(A)),eig=np.linalg.eigvalsh(A).tolist(),rho_j=float(max(abs(np.linalg.eigvals(TJ)))),rho_g=float(max(abs(np.linalg.eigvals(TG)))),relb=float(relb),relx=float(relx),amplification=float(relx/relb),perturbed=xp.tolist(),runs={m:solve(A,b,m,XREF,tol,max_iter) for m in METHODS})
if __name__=='__main__':
    import json
    print(json.dumps({s:experiment(q) for s,q in SCENARIOS.items()},ensure_ascii=False,indent=2))

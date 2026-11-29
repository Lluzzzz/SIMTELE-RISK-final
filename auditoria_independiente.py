"""Contraste independiente de referencias y métricas. Requiere NumPy, SciPy y mpmath."""
import json, math, subprocess
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline
import mpmath as mp
ROOT=Path(__file__).resolve().parent
mp.mp.dps=70
js="const s=require('./integracion.js');console.log(JSON.stringify(s.presets.flatMap((p,i)=>p.map((_,j)=>s.run(i,j)))))"
D=json.loads(subprocess.check_output(['node','-e',js],cwd=ROOT))
checks=[]
def check(d,quantity,observed,reference,atol=1e-10,rtol=1e-9):
    obs=np.asarray(observed,float); ref=np.asarray(reference,float)
    error=float(np.max(np.abs(obs-ref))); scale=float(np.max(np.abs(ref))); limit=atol+rtol*scale
    checks.append(dict(caso=d['name'],escenario=d['label'],magnitud=quantity,diferencia=error,limite=limit,cumple=bool(error<=limit)))
for d in D:
    p=d['params']; info=d['info']; id=d['id']
    if id==0:
        a,k,v0,tr=(p[x] for x in ('a','k','v0','tr'))
        def f(t,y):return [y[1],-a-k*y[1]]
        def event(t,y):return y[1]
        event.terminal=True;event.direction=-1
        z=solve_ivp(f,[0,v0/a+1],[0,v0],events=event,rtol=2e-13,atol=1e-14,method='DOP853',max_step=0.1)
        t=z.t_events[0][0];x=z.y_events[0][0][0]
        check(d,'Tiempo al evento v=0 (s)',info['tiempo_frenado_s'],t,2e-9,2e-10)
        check(d,'Distancia de frenado (m)',info['distancia_frenado_m'],x)
        check(d,'Distancia total (m)',info['distancia_total_m'],x+v0*tr)
    elif id==1:
        A=np.array(info['matrix']['A']);b=np.array(info['matrix']['b']);u=np.linalg.solve(A,b)
        check(d,'Solución de referencia por LAPACK',info['matrix']['ref'],u,1e-9,1e-9)
        check(d,'Número de condición 2',info['condicion'],np.linalg.cond(A,2),1e-9,1e-8)
        check(d,'Radio espectral Jacobi',info['rho_J'],max(abs(np.linalg.eigvals(np.eye(4)-np.diag(1/np.diag(A))@A))))
        check(d,'Radio espectral Gauss-Seidel',info['rho_GS'],max(abs(np.linalg.eigvals(-np.linalg.solve(np.tril(A),np.triu(A,1))))))
        f=lambda t:p['D0']+p['alpha']*t+p['beta']*t*t-p['umbral']
        upper=1.
        while f(upper)<0:upper*=2
        check(d,'Raíz positiva por Brent',info['dias_al_umbral'],brentq(f,0,upper,xtol=1e-10),1e-8,1e-8)
        for r in d['runs']:
            if r['group']=='Sistemas lineales':
                last=r['rows'][-1];x=np.array(last['state']); rr=np.linalg.norm(b-A@x)/np.linalg.norm(b)
                check(d,r['method']+' residuo relativo final',last['residual'],rr,1e-12,1e-8)
    elif id==2:
        m,c,k,F,w,x0,v0,T=(p[x] for x in ('m','c','k','F','w','x0','v0','T'))
        def f(t,y):return [y[1],(F*math.sin(w*t)-c*y[1]-k*y[0])/m,y[0]**2]
        ts=[r['t'] for r in d['curve']]; sol=solve_ivp(f,[0,T],[x0,v0,0],t_eval=ts,method='DOP853',rtol=2e-13,atol=1e-14)
        check(d,'Trayectoria analítica vs DOP853 (m)',[r['value'] for r in d['curve']],sol.y[0],1e-9,1e-9)
        check(d,'Integral acumulada independiente (m² s)',info['integral_m2_s'],sol.y[2,-1],1e-9,1e-9)
        check(d,'Amplitud máxima sobre misma malla (m)',info['amplitud_max_muestreada_m'],max(abs(sol.y[0])))
    else:
        xs=info['xs'];ys=info['ys'];xx=[mp.mpf(x) for x in xs];yy=[mp.mpf(y) for y in ys]
        spline=CubicSpline(xs,ys,bc_type='natural')
        def poly(t):
            t=mp.mpf(t);return float(sum(yy[i]*mp.fprod((t-xx[j])/(xx[i]-xx[j]) for j in range(len(xx)) if i!=j) for i in range(len(xx))))
        for r in d['runs']:
            ts=[a['t'] for a in r['rows']]; values=spline(ts) if r['method'].startswith('Spline') else [poly(t) for t in ts]
            check(d,r['method']+' reconstrucción independiente', [a['value'] for a in r['rows']],values,1e-8,1e-8)
            check(d,r['method']+' RMSE',r['value'],np.sqrt(np.mean((np.array(values)-np.sin(ts))**2)),1e-8,1e-8)
    # Recalcular indicadores sin reutilizar el código JavaScript. Se distinguen normas de errores escalares.
    for r in d['runs']:
        rows=r['rows']; last=rows[-1]
        if r['group']=='Sistemas lineales':
            e=[np.linalg.norm(np.array(a['state'])-np.array(info['matrix']['ref'])) for a in rows]
        else:e=[abs(a['value']-a['ref']) for a in rows]
        check(d,r['method']+' errores por registro',[a['abs'] for a in rows],e,1e-12,1e-12)
        if r['group']=='Raíces' and r['converged']:
            
            if id==0:
                t=r['value']; v=p['v0']-p['a']*t if p['k']==0 else (p['v0']+p['a']/p['k'])*math.exp(-p['k']*t)-p['a']/p['k']
                residual=abs(v)
            else: residual=abs(p['D0']+p['alpha']*r['value']+p['beta']*r['value']**2-p['umbral'])
            check(d,r['method']+' residuo final independiente',residual,0,d['tol']*1.001,0)
        if r['group']=='Interpolación':check(d,r['method']+' RMSE desde tabla',r['value'],math.sqrt(sum(x*x for x in e)/len(e)))
report={'escenarios':len(D),'ejecuciones':sum(len(d['runs']) for d in D),'registros':sum(len(r['rows']) for d in D for r in d['runs']),'controles':len(checks),'aprobados':sum(c['cumple'] for c in checks),'checks':checks}
(ROOT/'auditoria_independiente.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print({k:v for k,v in report.items() if k!='checks'})
for c in checks:
    if not c['cumple']:print('FALLO:',c)
assert all(c['cumple'] for c in checks)

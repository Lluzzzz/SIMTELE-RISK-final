"""Contraste de las integraciones nuevas con SciPy y aritmética multiprecisión."""
import json, math
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicHermiteSpline, CubicSpline
from scipy.integrate import trapezoid, simpson
from scipy.optimize import brentq
import mpmath as mp
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'experimentos_integrados.json').read_text())[:12];checks=[]
def check(label,a,b,atol=1e-9,rtol=1e-9):
    error=abs(a-b);limit=atol+rtol*abs(b);checks.append(dict(control=label,valor=float(a),referencia=float(b),error=float(error),limite=float(limit),ok=bool(error<=limit)))
for d in D:
    p=d['params']; e=d['extension']; k=f"{d['id']+1}/{d['scenario']+1}"
    if d['id'] in (0,2):
        for r in [r for r in d['runs'] if r['group']=='EDO']:
            ts=np.array([a['t'] for a in r['rows']]);y=np.array([a['state'] for a in r['rows']]);f=CubicHermiteSpline(ts,y[:,1] if d['id']==0 else y[:,0],-p['a']-p['k']*y[:,1] if d['id']==0 else y[:,1]); g=lambda t:f(t) if d['id']==0 else f(t)**2
            for a in [a for a in e['runs'] if a['source']==r['method']]:
                for z in a['rows']:
                    n=z['t'];x=np.linspace(0,ts[-1],n+1)
                    if 'Trapecio' in a['method']:ref=trapezoid(g(x),x=x)
                    elif 'Simpson' in a['method']:ref=simpson(g(x),x=x)
                    else:
                        R=[]
                        for i in range(int(math.log2(n))+1):
                            xx=np.linspace(0,ts[-1],2**i+1);row=[trapezoid(g(xx),x=xx)]
                            for j in range(1,i+1):row.append(row[-1]+(row[-1]-R[-1][j-1])/(4**j-1))
                            R.append(row)
                        ref=R[-1][-1]
                    check(f'{k} {a["method"]} n={n}',z['value'],ref)
    elif d['id']==1:
        lin=d['info']['matrix'];u=np.linalg.solve(lin['A'],lin['b']);D0=e['scale']*u[0];check(f'{k} D0 calibrado',e['D0'],D0,1e-10,1e-9)
        for r in e['runs']:
            f=lambda t:e['D0']+p['alpha']*t+p['beta']*t*t-p['umbral'];ref=brentq(f,*r['interval']);check(f'{k} {r["method"]}',r['value'],ref,2e-8,2e-10)
    else:
        cal=e['cal']; u=np.linalg.solve(cal['A'],cal['b']);actual=next(r for r in cal['runs'] if r['method']=='LU')['rows'][-1]['x'];
        for i,(a,b) in enumerate(zip(actual,u)):check(f'{k} sesgo {i+1}',a,b,1e-8,1e-8)
        xs=d['info']['xs'];ys=e['corrected'];mp.mp.dps=70;xx=list(map(mp.mpf,xs));yy=list(map(mp.mpf,ys));
        def poly(t):
            t=mp.mpf(t);return float(sum(yy[i]*mp.fprod((t-xx[j])/(xx[i]-xx[j]) for j in range(len(xx)) if j!=i) for i in range(len(xx))))
        spline=CubicSpline(xs,ys,bc_type='natural');
        for c in e['crossings']:
            if c['ref'] is None:continue
            f=spline if c['method'].startswith('Spline') else poly;ref=brentq(lambda t:f(t)-e['threshold'],*c['interval']);check(f'{k} {c["method"]} cruce',c['ref'],ref,2e-8,2e-9)
        for r in [r for r in e['runs'] if r['group']=='Reconstrucción calibrada']:
            f=spline if r['method'].startswith('Spline') else poly;v=math.sqrt(sum((f(z['t'])-z['ref'])**2 for z in r['rows'])/len(r['rows']));check(f'{k} {r["method"]} RMSE',r['value'],v,1e-8,2e-8)
result=dict(total=len(checks),aprobados=sum(c['ok'] for c in checks),controles=checks);(ROOT/'contraste_integracion.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(result['total'],result['aprobados']);assert result['total']==result['aprobados'],[c for c in checks if not c['ok']]

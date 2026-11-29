from pathlib import Path
import json, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'experimentos_integrados.json').read_text())[:12]
for index, name, xlabel,ylabel in [(2,'integracion_freno','Tiempo de frenado (s)','Velocidad RK (m/s)'),(8,'integracion_viento','Tiempo (s)','Desplazamiento al cuadrado (m²)'),(4,'integracion_deterioro','Tiempo (días)','Indicador de deterioro')]:
 d=D[index];fig,ax=plt.subplots(figsize=(7,2.7),layout='constrained')
 for s in d['extension']['series']:
  x,y=zip(*s['points']);ax.plot(x,y,label=s['name'],linewidth=1.7)
 ax.set(xlabel=xlabel,ylabel=ylabel);ax.grid(alpha=.25);ax.legend(fontsize=8);fig.savefig(ROOT/(name+'.png'),dpi=180);plt.close(fig)
d=D[11];fig,axs=plt.subplots(1,2,figsize=(7.5,3),layout='constrained');
for s in d['extension']['series']:
 x,y=zip(*s['points']);axs[0].plot(x,y,label=s['name'].split(' (')[0],linewidth=1.4)
 if s['name'] in ('Referencia limpia','Umbral','Spline cúbico natural'):axs[1].plot(x,y,label=s['name'],linewidth=1.5)
for ax,title in zip(axs,['Todos los interpoladores','Detalle spline y referencia']):ax.set(xlabel='Tiempo (s)',ylabel='Señal normalizada',title=title);ax.grid(alpha=.25);ax.legend(fontsize=6)
fig.savefig(ROOT/'integracion_sensores.png',dpi=200);plt.close(fig)

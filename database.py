"""Persistencia relacional local de los experimentos completos."""
import sqlite3, json, uuid
from datetime import datetime, timezone
from pathlib import Path
DB=Path(__file__).with_name('simtele.sqlite3')
SCHEMA='''PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS caso_estudio(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,modelo_version TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS escenario(id TEXT PRIMARY KEY,caso_id INTEGER NOT NULL REFERENCES caso_estudio(id),tipo TEXT NOT NULL,parametros_json TEXT NOT NULL,fuente_datos TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS simulacion(id TEXT PRIMARY KEY,escenario_id TEXT NOT NULL REFERENCES escenario(id),fecha TEXT NOT NULL,estado TEXT NOT NULL,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ejecucion_metodo(id TEXT PRIMARY KEY,simulacion_id TEXT NOT NULL REFERENCES simulacion(id),metodo TEXT NOT NULL,tolerancia REAL,paso REAL,max_iter INTEGER,convergio INTEGER);
CREATE TABLE IF NOT EXISTS iteracion_resultado(id TEXT PRIMARY KEY,ejecucion_id TEXT NOT NULL REFERENCES ejecucion_metodo(id),numero INTEGER,aproximacion_json TEXT,residual REAL,error_abs REAL,error_rel REAL);
CREATE TABLE IF NOT EXISTS resultado_resumen(id TEXT PRIMARY KEY,ejecucion_id TEXT UNIQUE NOT NULL REFERENCES ejecucion_metodo(id),referencia TEXT,valor_json TEXT,metrica_error_json TEXT,interpretacion TEXT);
CREATE INDEX IF NOT EXISTS ix_ejec ON ejecucion_metodo(simulacion_id);
CREATE INDEX IF NOT EXISTS ix_iter ON iteracion_resultado(ejecucion_id);'''
def dump(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'))
def connect(path=DB):
    c=sqlite3.connect(path);c.executescript(SCHEMA);return c
def save(d,path=DB):
    key=str(uuid.uuid4()); sid=key+'-esc'; date=datetime.now(timezone.utc).isoformat(); c=connect(path)
    try:
        with c:
            c.execute('INSERT OR IGNORE INTO caso_estudio VALUES(?,?,?)',(d['id'],d['name'],d['version']))
            c.execute('INSERT INTO escenario VALUES(?,?,?,?,?)',(sid,d['id'],d['label'],dump(d['params']),'Sintéticos'))
            c.execute('INSERT INTO simulacion VALUES(?,?,?,?,?)',(key,sid,date,'calculado',dump(d)))
            for i,r in enumerate(d['runs']+d.get('extension',{}).get('runs',[])+d.get('custom',{}).get('runs',[])):
                eid=f'{key}-{i}';c.execute('INSERT INTO ejecucion_metodo VALUES(?,?,?,?,?,?,?)',(eid,key,r['method'],d['tol'],r.get('step'),d['max'],int(r['converged'])))
                c.executemany('INSERT INTO iteracion_resultado VALUES(?,?,?,?,?,?,?)',[(f'{eid}-{j}',eid,j,dump(a),a.get('residual'),a['abs'],a['rel']) for j,a in enumerate(r['rows'])])
                c.execute('INSERT INTO resultado_resumen VALUES(?,?,?,?,?,?)',(eid,eid,dump(r['ref']),dump(r['value']),dump({k:r[k] for k in ('abs','rel','pct')}),r['criterion']))
        return key
    finally:c.close()
def read(key,path=DB):
    c=connect(path)
    try:
        r=c.execute('SELECT id,fecha,payload FROM simulacion WHERE id=?',(key,)).fetchone()
        if not r:return None
        d=json.loads(r[2]);return dict(id=r[0],fecha=r[1],name=d['name'],label=d['label'],payload=d)
    finally:c.close()
def listing(path=DB):
    c=connect(path)
    try:return [dict(id=r[0],fecha=r[1],name=r[2],label=r[3]) for r in c.execute('SELECT s.id,s.fecha,c.nombre,e.tipo FROM simulacion s JOIN escenario e ON s.escenario_id=e.id JOIN caso_estudio c ON e.caso_id=c.id ORDER BY s.fecha DESC')]
    finally:c.close()

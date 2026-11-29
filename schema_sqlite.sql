PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS caso_estudio(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,modelo_version TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS escenario(id TEXT PRIMARY KEY,caso_id INTEGER NOT NULL REFERENCES caso_estudio(id),tipo TEXT NOT NULL,parametros_json TEXT NOT NULL,fuente_datos TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS simulacion(id TEXT PRIMARY KEY,escenario_id TEXT NOT NULL REFERENCES escenario(id),fecha TEXT NOT NULL,estado TEXT NOT NULL,payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS ejecucion_metodo(id TEXT PRIMARY KEY,simulacion_id TEXT NOT NULL REFERENCES simulacion(id),metodo TEXT NOT NULL,tolerancia REAL,paso REAL,max_iter INTEGER,convergio INTEGER);
CREATE TABLE IF NOT EXISTS iteracion_resultado(id TEXT PRIMARY KEY,ejecucion_id TEXT NOT NULL REFERENCES ejecucion_metodo(id),numero INTEGER,aproximacion_json TEXT,residual REAL,error_abs REAL,error_rel REAL);
CREATE TABLE IF NOT EXISTS resultado_resumen(id TEXT PRIMARY KEY,ejecucion_id TEXT UNIQUE NOT NULL REFERENCES ejecucion_metodo(id),referencia TEXT,valor_json TEXT,metrica_error_json TEXT,interpretacion TEXT);
CREATE INDEX IF NOT EXISTS ix_ejec ON ejecucion_metodo(simulacion_id);
CREATE INDEX IF NOT EXISTS ix_iter ON iteracion_resultado(ejecucion_id);

-- Modelo relacional de referencia PostgreSQL. La aplicación local usa SQLite (schema_sqlite.sql).
CREATE TABLE caso_estudio(id BIGSERIAL PRIMARY KEY,nombre TEXT UNIQUE NOT NULL,modelo_version TEXT NOT NULL);
CREATE TABLE escenario(id BIGSERIAL PRIMARY KEY,caso_id BIGINT NOT NULL REFERENCES caso_estudio(id),tipo TEXT NOT NULL CHECK(tipo IN ('NORMAL','ESTRÉS','MAL_CONDICIONADO')),parametros_json JSONB NOT NULL,fuente_datos TEXT NOT NULL);
CREATE TABLE simulacion(id BIGSERIAL PRIMARY KEY,escenario_id BIGINT NOT NULL REFERENCES escenario(id),fecha TIMESTAMPTZ DEFAULT now(),equipo TEXT,estado TEXT NOT NULL);
CREATE TABLE ejecucion_metodo(id BIGSERIAL PRIMARY KEY,simulacion_id BIGINT NOT NULL REFERENCES simulacion(id),metodo TEXT NOT NULL,tolerancia DOUBLE PRECISION,paso DOUBLE PRECISION,max_iter INTEGER,convergio BOOLEAN,tiempo_ms DOUBLE PRECISION);
CREATE TABLE iteracion_resultado(id BIGSERIAL PRIMARY KEY,ejecucion_id BIGINT NOT NULL REFERENCES ejecucion_metodo(id),numero INTEGER NOT NULL,aproximacion_json JSONB NOT NULL,residual DOUBLE PRECISION,error_abs DOUBLE PRECISION,error_rel DOUBLE PRECISION,UNIQUE(ejecucion_id,numero));
CREATE TABLE resultado_resumen(id BIGSERIAL PRIMARY KEY,ejecucion_id BIGINT UNIQUE NOT NULL REFERENCES ejecucion_metodo(id),referencia JSONB,valor_json JSONB,metrica_error_json JSONB,interpretacion TEXT);

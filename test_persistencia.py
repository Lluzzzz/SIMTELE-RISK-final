"""Prueba reproducible: cerrar conexión, recuperar y relanzar con Node."""
import json, sqlite3, subprocess, tempfile, unittest
from pathlib import Path
import database
ROOT=Path(__file__).resolve().parent
class Persistencia(unittest.TestCase):
    def test_12_experimentos(self):
        datos=json.loads((ROOT/'experimentos_semana2.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/'test.sqlite3'
            ids=[database.save(d,db) for d in datos]
            self.assertEqual(len(database.listing(db)),12)
            for k,d in zip(ids,datos):
                self.assertEqual(database.read(k,db)['payload'],d)
            recuperados=[database.read(k,db)['payload'] for k in ids]
            js="const s=require('./integracion.js');let a=JSON.parse(require('fs').readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(a.map(d=>s.run(d.id,d.scenario,d.params,d.tol,d.max))));"
            r=subprocess.run(['node','-e',js],input=json.dumps(recuperados),text=True,cwd=ROOT,capture_output=True,check=True)
            self.assertEqual(json.loads(r.stdout),recuperados)
            with sqlite3.connect(db) as c:
                self.assertEqual(c.execute('SELECT COUNT(*) FROM iteracion_resultado').fetchone()[0],4621)
                self.assertEqual(c.execute('PRAGMA foreign_key_check').fetchall(),[])
if __name__=='__main__':unittest.main()

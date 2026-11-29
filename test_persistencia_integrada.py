import json, sqlite3, tempfile, unittest, subprocess
from pathlib import Path
import database
ROOT=Path(__file__).resolve().parent
class Integrada(unittest.TestCase):
    def test_completa(self):
        subprocess.run(['node','test_integracion_completa.js'],cwd=ROOT,check=True,capture_output=True)
        data=json.loads((ROOT/'experimentos_integrados.json').read_text())
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'prueba.sqlite3'; ids=[database.save(d,p) for d in data]
            recovered=[database.read(k,p)['payload'] for k in ids]
            self.assertEqual(recovered,data)
            code="const S=require('./integracion'),V=require('./vinculos');let ds=JSON.parse(require('fs').readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(ds.map(d=>V.enrich(S.run(d.id,d.scenario,d.params,d.tol,d.max),d.extension.settings,d.custom?.input))));"
            actual=json.loads(subprocess.run(['node','-e',code],cwd=ROOT,input=json.dumps(recovered),text=True,capture_output=True,check=True).stdout)
            self.assertEqual(actual,recovered)
            with sqlite3.connect(p) as c:
                runs=sum(len(d['runs'])+len(d['extension']['runs'])+len(d.get('custom',{}).get('runs',[])) for d in data)
                self.assertEqual(c.execute('select count(*) from ejecucion_metodo').fetchone()[0],runs)
                self.assertEqual(c.execute('pragma foreign_key_check').fetchall(),[])
if __name__=='__main__':unittest.main()

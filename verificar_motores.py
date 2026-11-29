"""Contrasta las historias de Python y JavaScript en los escenarios oficiales."""
from pathlib import Path
import json
import subprocess
import numpy as np
from motor import experiment, SCENARIOS

ROOT = Path(__file__).resolve().parent
if __name__ == '__main__':
    count = 0
    max_difference = 0.0
    for name, q in SCENARIOS.items():
        py = experiment(q)
        js = json.loads(subprocess.check_output(['node', '-e', f'console.log(JSON.stringify(require("./motor-web.js").experiment({q})))'], cwd=ROOT))
        for method, a in py['runs'].items():
            b = js['runs'][method]
            assert a['converged'] == b['converged'], (name, method)
            assert [r['k'] for r in a['history']] == [r['k'] for r in b['history']], (name, method)
            x = np.array([r['x'] for r in a['history']]); y = np.array([r['x'] for r in b['history']])
            np.testing.assert_allclose(x, y, rtol=1e-8, atol=1e-9)
            max_difference = max(max_difference, float(np.max(np.abs(x-y))))
            count += len(x)
            print(name, method, 'pasos:', a['history'][-1]['k'], 'cumple:', a['converged'])
        np.testing.assert_allclose(py['perturbed'], js['perturbed'], rtol=1e-8, atol=1e-9)
        np.testing.assert_allclose(py['cond'], js['cond'], rtol=1e-8)
    print(f'Historias comparadas: {count}; diferencia absoluta máxima por componente: {max_difference:.6e}')

import unittest
import numpy as np
from motor import *
class Tests(unittest.TestCase):
    def test_spd(self):
        for q in SCENARIOS.values():
            A,b=problem(q); self.assertTrue(np.all(np.linalg.eigvalsh(A)>0)); np.testing.assert_allclose(b,A@XREF)
    def test_normal(self):
        for m,r in experiment(1)['runs'].items():
            self.assertTrue(r['converged'],m); self.assertLess(r['history'][-1]['error_abs'],1e-8)
    def test_stress(self):
        for m,r in experiment(.1)['runs'].items(): self.assertTrue(r['converged'],m)
    def test_ill(self):
        e=experiment(1e-6); self.assertGreater(e['cond'],1e6); self.assertGreater(e['amplification'],1e4)
        self.assertFalse(e['runs']['Jacobi']['converged']); self.assertFalse(e['runs']['Gauss-Seidel']['converged']); self.assertTrue(e['runs']['LU']['converged'])
    def test_lu(self):
        e=experiment(1); r=e['runs']['LU']; np.testing.assert_allclose(np.array(r['P'])@e['A'],np.array(r['L'])@r['U'],atol=1e-12)
    def test_zero_ref(self): self.assertIsNone(metrics(np.eye(4),np.zeros(4),np.zeros(4),np.zeros(4))['error_rel'])
    def test_validation(self):
        with self.assertRaises(ValueError): problem(0)
    def test_sensitivity_exact(self):
        for q in SCENARIOS.values():
            e=experiment(q)
            np.testing.assert_allclose(np.array(e['perturbed'])-XREF,np.full(4,1e-5/q),rtol=1e-8,atol=1e-10)
            self.assertAlmostEqual(e['cond']/(1+(2+np.sqrt(2))/q),1,places=7)
    def test_all_histories(self):
        for q in SCENARIOS.values():
            e=experiment(q); A,b=problem(q)
            for m,r in e['runs'].items():
                for row in r['history']:
                    x=np.array(row['x']); self.assertAlmostEqual(row['residual'],np.linalg.norm(b-A@x),places=13)
                    self.assertAlmostEqual(row['error_abs'],np.linalg.norm(x-XREF),places=13)
                self.assertEqual(r['converged'],r['history'][-1]['residual_rel']<=1e-10)
    def test_pivot(self):
        A=np.array([[0,2,0,0],[1,1,0,0],[0,0,3,0],[0,0,0,4.]])
        b=A@XREF; r=solve(A,b,'LU',XREF)
        np.testing.assert_allclose(np.array(r['P'])@A,np.array(r['L'])@r['U'],atol=1e-12)
        np.testing.assert_allclose(r['history'][-1]['x'],XREF,atol=1e-12)
    def test_cg_rejects_non_spd(self):
        A=np.diag([1,1,1,-1.]); b=A@XREF
        with self.assertRaises(ValueError): solve(A,b,'Gradiente conjugado',XREF)
    def test_zero_rhs(self):
        for m in METHODS:
            r=solve(np.eye(4),np.zeros(4),m,np.zeros(4)); self.assertTrue(r['converged']);self.assertIsNone(r['history'][-1]['residual_rel'])
    def test_invalid_inputs(self):
        for q in [float('nan'),float('inf'),1e-20,-1,1e9]:
            with self.assertRaises(ValueError): problem(q)
        A,b=problem(1)
        for tol,n in [(0,100),(.1,0),(1e-10,3.5)]:
            with self.assertRaises(ValueError): solve(A,b,'Jacobi',XREF,tol,n)
    def test_manual_jacobi(self):
        h=experiment(1)['runs']['Jacobi']['history'][1]
        np.testing.assert_allclose(h['x'],[.425,.25,.7/3,.3]);self.assertAlmostEqual(h['error_pct'],58.78609611018592)
if __name__=='__main__': unittest.main()

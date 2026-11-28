import unittest
import numpy as np
import pandas as pd
from src.protest_analysis.spatial.gaussian import aicc, bisquare, haversine, ordered, weighted


class MathematicalContracts(unittest.TestCase):
    def test_manual_and_normal_equation(self):
        x = np.column_stack([np.ones(3), np.arange(3)])
        y = np.array([1.,2.,4.])
        for weights, expected in [(np.ones(3), [5/6,1.5]), (np.array([1.,1.,0.]), [1.,1.])]:
            b, pred, row, _ = weighted(x,y,x[1],weights)
            np.testing.assert_allclose(b, expected)
            np.testing.assert_allclose(x.T @ (weights*(y-x@b)), 0, atol=1e-12)
            self.assertAlmostEqual(pred, row@y)

    def test_distance_kernel(self):
        d = haversine([0,0], np.array([[0,0],[1,0],[2,0],[3,0]]))
        np.testing.assert_allclose(d,np.arange(4)*6371*np.pi/180,atol=1e-10)
        w = bisquare(d,3)
        self.assertTrue(w[0]>w[1]>w[2]>w[3])
        self.assertEqual(w[3],0)

    def test_invalid_design(self):
        with self.assertRaises(ValueError):
            weighted(np.ones((3,2)),np.ones(3),np.ones(2),np.ones(3))
        with self.assertRaises(ValueError):
            bisquare(np.arange(4),5)

    def test_order(self):
        f = pd.DataFrame({"bps_kabkota":["3276","1101"],"x":[2,1]})
        self.assertEqual(ordered(f).x.tolist(),[1,2])
        with self.assertRaises(ValueError):
            ordered(pd.concat([f,f]))

    def test_library(self):
        from mgwr.gwr import GWR
        rng = np.random.default_rng(42)
        coords = rng.uniform([100,-5],[107,4],(30,2))
        x = rng.normal(size=(30,2))
        y = 1+x[:,0]+rng.normal(size=30)
        model = GWR(coords,y[:,None],x,15,fixed=False,spherical=True,hat_matrix=True,n_jobs=1).fit()
        design = np.column_stack([np.ones(len(x)),x])
        rows = [weighted(design,y,design[i],bisquare(haversine(p,coords),15)) for i,p in enumerate(coords)]
        beta,pred,s,_ = map(np.asarray,zip(*rows))
        rss = np.sum((y-pred)**2)
        for actual, reference in [(beta,model.params),(pred,model.predy.ravel()),(s,model.S),
                (s.trace(),model.tr_S),(rss,model.resid_ss),(aicc(rss,len(y),s.trace()),model.aicc),
                (1-rss/np.sum((y-y.mean())**2),model.R2)]:
            np.testing.assert_allclose(actual,reference,rtol=1e-8,atol=1e-9)

    def test_spatial_holdout_isolation(self):
        from scripts.validate_core import blocks, local
        ids = np.arange(25)
        x = (ids**2).reshape(-1,1)
        y = np.sin(ids)
        distance = np.abs(ids[:,None]-ids)
        folds = blocks(ids,ids,5)
        np.testing.assert_array_equal(np.sort(np.concatenate(folds)),ids)
        for test in folds:
            train = np.setdiff1d(ids,test)
            before = local(x,y,distance,train,test,10)[1]
            poisoned = y.copy()
            poisoned[test] = np.nan
            np.testing.assert_allclose(local(x,poisoned,distance,train,test,10)[1],before)

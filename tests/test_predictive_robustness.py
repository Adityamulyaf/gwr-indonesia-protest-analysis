import unittest

import numpy as np

from scripts.predictive_robustness import grid, split


class RobustnessContracts(unittest.TestCase):
    def test_grid_includes_common_inner_limit(self):
        cfg = {"grid_min":32,"grid_step":16,"upper_refinement":[0,1,2,4,8]}
        candidates = grid(309,cfg)
        self.assertEqual(candidates[-3:],[307,308,309])
        self.assertIn(256,candidates)
        self.assertEqual(candidates,sorted(set(candidates)))

    def test_buffer_within_outer_training(self):
        ids = np.arange(10)
        d = np.abs(ids[:,None]-ids)*50
        train = split(ids,[0,1],d,100)
        np.testing.assert_array_equal(train,np.arange(3,10))
        inner = split(train,[6],d,100)
        np.testing.assert_array_equal(inner,[3,4,8,9])

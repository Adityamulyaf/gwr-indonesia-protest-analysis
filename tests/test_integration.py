import unittest

import geopandas as gpd
import pandas as pd
from shapely.geometry import MultiPolygon, box

from src.protest_analysis.data.integrate import KEY, TOTALS, combine, coordinates, reconcile


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.left = pd.DataFrame({KEY:["0101","0102"],"nama_kabkota":["A","B"]})
        self.right = self.left.assign(value=[2,3]).iloc[::-1]

    def test_join_by_code(self):
        joined = combine(self.left,self.right)
        self.assertEqual(joined.value.tolist(),[2,3])
        self.assertEqual(joined[KEY].tolist(),["0101","0102"])

    def test_membership_and_identity(self):
        for frame in [self.right.iloc[:1],self.right.assign(nama_kabkota="X"),
                      self.right.assign(bps_kabkota=["0201","0202"])]:
            with self.assertRaises(ValueError):
                combine(self.left,frame)

    def test_missing_and_duplicate(self):
        for frame in [self.right.assign(value=None),pd.concat([self.right,self.right])]:
            with self.assertRaises(ValueError):
                combine(self.left,frame)

    def test_archipelago(self):
        islands = MultiPolygon([box(100,0,101,1),box(105,0,105.8,1)])
        geo = gpd.GeoDataFrame({KEY:["0101"],"bps_provinsi":["01"],"nama_bps":["A"]},
                               geometry=[islands],crs=4326)
        point = coordinates(geo).iloc[0]
        self.assertTrue(100 < point.longitude < 101 and 0 < point.latitude < 1)
        self.assertFalse(point.centroid_interior)
        self.assertEqual(point.part_count,2)
        with self.assertRaises(ValueError):
            coordinates(pd.concat([geo,geo],ignore_index=True))

    def test_totals(self):
        frame = pd.DataFrame([TOTALS])
        reconcile(frame)
        with self.assertRaises(ValueError):
            reconcile(frame.assign(y_enhanced=0))

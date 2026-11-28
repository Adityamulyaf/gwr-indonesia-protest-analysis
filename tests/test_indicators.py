import unittest

import pandas as pd

from src.protest_analysis.data.indicators import join_indicator, match_name, number


class IndicatorTests(unittest.TestCase):
    def setUp(self):
        self.master = pd.DataFrame({
            "bps_kabkota":["3201","3271","9403","9471","9501","1277"],
            "bps_provinsi":["32","32","94","94","95","12"],
            "nama_kabkota":["KAB. BOGOR","KOTA BOGOR","KAB. JAYAPURA","KOTA JAYAPURA",
                            "KAB. MERAUKE","KOTA PADANG SIDEMPUAN"]})

    def test_district_and_city(self):
        self.assertEqual(match_name(self.master,"32","Bogor"),"3201")
        self.assertEqual(match_name(self.master,"32","Kota Bogor"),"3271")

    def test_province_scopes_identical_names(self):
        data = self.master.copy()
        data.loc[5,"nama_kabkota"] = "KAB. BOGOR"
        self.assertEqual(match_name(data,"12","Bogor"),"1277")
        with self.assertRaises(ValueError):
            match_name(data,"11","Bogor")

    def test_historical_membership_and_explicit_alias(self):
        self.assertEqual(match_name(self.master,"94","Merauke",historical=True),"9501")
        with self.assertRaises(ValueError):
            match_name(self.master,"94","Merauke")
        self.assertEqual(match_name(self.master,"12","Kota Padangsidimpuan"),"1277")

    def test_decimal_and_population_units(self):
        self.assertEqual(number("1.078,4","ribu jiwa"),1078400)
        self.assertEqual(number("98.633","jiwa"),98633)
        self.assertEqual(number("7,05","persen"),7.05)
        self.assertEqual(number("10,64","tahun"),10.64)
        for raw,unit in [("0","jiwa"),("10,2","jiwa"),("10.64","tahun"),("101","persen")]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                number(raw,unit)

    def test_missing_preserved(self):
        for raw in [None,"","...","–","NA"]:
            self.assertIsNone(number(raw,"persen"))
        frame = pd.DataFrame({"bps_kabkota":["3201"],"v":[0]})
        merged=join_indicator(self.master,frame,"v")
        self.assertEqual(merged.v.isna().sum(),5)
        self.assertEqual(merged.v.iloc[0],0)

    def test_codes_and_aggregate_rejected(self):
        for code in ["3200","9999","0001","321",3201,None]:
            with self.subTest(code=code), self.assertRaises(ValueError):
                join_indicator(self.master,pd.DataFrame({"bps_kabkota":[code],"v":[1]}),"v")

    def test_duplicate_on_either_side_or_both_fails(self):
        frame=pd.DataFrame({"bps_kabkota":["3201"],"v":[7.05]})
        for left,right in [(self.master,pd.concat([frame,frame])),
                           (pd.concat([self.master,self.master]),frame),
                           (pd.concat([self.master,self.master]),pd.concat([frame,frame]))]:
            with self.assertRaises(pd.errors.MergeError):
                join_indicator(left,right,"v")

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from scripts.reconcile_dataset import cells, keyed, read_table


class ReconciliationContracts(unittest.TestCase):
    def setUp(self):
        self.body = {"status":"OK", "data-availability":"available",
                     "var":[{"val":2824}], "turvar":[{"val":"585"}],
                     "tahun":[{"val":124,"label":"2024"}],
                     "vervar":[{"val":3276},{"val":3173}],
                     "datacontent":{"327628245851240":6.27}}

    def test_join_uses_code_order(self):
        frame = pd.DataFrame({"bps_kabkota":["3276","3173"], "value":[2,1]})
        result = keyed(frame, expected=["3173","3276"])
        self.assertEqual(result.value.to_dict(), {"3173":1, "3276":2})

    def test_key_contract(self):
        for keys in (["3276","3276"], ["3276", None], ["3276","3173.0"], ["3276","9999"]):
            with self.subTest(keys=keys), self.assertRaises(ValueError):
                keyed(pd.DataFrame({"bps_kabkota":keys}), expected=["3276","3173"])

    def test_absent_cell_is_missing_and_zero_is_preserved(self):
        result = cells(self.body,2824,585,["3173","3276"])
        self.assertTrue(pd.isna(result["3173"]))
        self.assertEqual(result["3276"],6.27)
        self.body["datacontent"]["317328245851240"] = 0
        self.assertEqual(cells(self.body,2824,585,["3173"]).iloc[0],0)

    def test_year_variable_and_category(self):
        for var, cat in ((415,585),(2824,0)):
            with self.subTest(var=var,cat=cat), self.assertRaises(ValueError):
                cells(self.body,var,cat,["3276"])
        self.body["tahun"] = [{"val":123,"label":"2023"}]
        with self.assertRaises(ValueError):
            cells(self.body,2824,585,["3276"])

    def test_duplicate_bps_label_key(self):
        self.body["vervar"].append({"val":3276})
        with self.assertRaises(ValueError):
            cells(self.body,2824,585,["3276"])

    def test_unavailable_source_page(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "413.html"
            path.write_text("<p>No verified table</p>", encoding="utf8")
            with self.assertRaises(ValueError):
                read_table(path)

import unittest
from validate_metrics import all_metrics

M = {x["sku"]: x for x in all_metrics()}

class TestSOPBusinessRules(unittest.TestCase):
    def test_12_skus(self):
        self.assertEqual(len(M), 12)

    def test_pooled_m4(self):
        self.assertEqual(M["Manuka Honey MGO 263+ 250g"]["m4"], 1604)

    def test_revenue_opportunity(self):
        self.assertEqual(M["Manuka Honey MGO 850+ 500g"]["revenue"], 26837.56)

    def test_bioactive_trend_uses_m2(self):
        self.assertEqual(M["Bioactive Blend Energy 250g"]["trend"], 0.2597)

    def test_propolis_phaseout(self):
        self.assertEqual(M["Propolis Tincture 30ml"]["action"], "PHASE_OUT_MONITOR")
        self.assertFalse(M["Propolis Tincture 30ml"]["needs_reorder"])

    def test_1700_shortfall(self):
        self.assertEqual(M["Manuka Honey MGO 1700+ 100g"]["shortfall"], 260)

    def test_energy_reorder(self):
        self.assertTrue(M["Bioactive Blend Energy 250g"]["needs_reorder"])
        self.assertEqual(M["Bioactive Blend Energy 250g"]["shortfall"], 36)

    def test_mgo514_500_is_explicit_manual_watch(self):
        m = M["Manuka Honey MGO 514+ 500g"]
        self.assertEqual(m["shortfall"], 4)
        self.assertEqual(m["action"], "WATCH_HOLD")
        self.assertFalse(m["needs_reorder"])

    def test_four_actionable_reorders(self):
        self.assertEqual(sum(x["needs_reorder"] for x in M.values()), 4)

if __name__ == "__main__":
    unittest.main()

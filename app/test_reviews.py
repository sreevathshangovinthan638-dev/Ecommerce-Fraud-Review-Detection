import unittest
import pandas as pd
from review import signals, trust

class Reviews(unittest.TestCase):
    def test_signals(self):
        result=signals("NOT good good!!!",["not   good good!!!"])
        self.assertTrue(result["duplicate"])
        self.assertTrue(result["repeated"])
        self.assertEqual(signals("not good",[])["sentiment"],"negative")
        self.assertEqual(signals("excellent",[])["sentiment"],"positive")
        self.assertEqual(signals("badminton",[])["sentiment"],"neutral")

    def test_trust(self):
        d=pd.DataFrame({"product":["A","A","B"],"risk":[0.2,0.6,0.9]})
        self.assertEqual(trust(d).loc["A","trust"],60)
        self.assertEqual(trust(d).loc["B","size"],1)


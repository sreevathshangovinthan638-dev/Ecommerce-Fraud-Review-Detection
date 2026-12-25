import unittest
import os
from pathlib import Path


class TestApp(unittest.TestCase):
    def test_flow(self):
        from streamlit.testing.v1 import AppTest

        os.environ["DASH_PASSWORD"] = "testing-local-only"
        app = AppTest.from_file("app.py", default_timeout=120)
        app.session_state["signed"] = True
        app.run()
        self.assertFalse(app.exception)
        if Path("engine.py").exists():
            from engine import fit, predict
            import pandas as pd

            for f in Path(".").glob("*.csv"):
                data = pd.read_csv(f)
                bundle = fit(data, "normal" if f.stem == "traffic" else "0")
                pred, weights = predict(data.drop(columns="label").iloc[:1], bundle)
                print(f, bundle[-2])
                self.assertTrue(0 <= pred["risk"] <= 1)
                self.assertTrue(len(weights))
        else:
            app.checkbox[0].check().run()
            self.assertTrue(app.error)
            self.assertFalse(app.exception)
            if not Path("forecast.py").exists():
                app.checkbox[0].uncheck()
                app.checkbox[1].check().run()
                self.assertTrue(app.error)
                self.assertFalse(app.exception)

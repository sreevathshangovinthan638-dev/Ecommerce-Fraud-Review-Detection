from pathlib import Path
import joblib,pandas as pd
from engine import fit
for path in Path(".").glob("*.csv"):
    if path.stem in ("reviews","transactions","traffic"):
        joblib.dump(fit(pd.read_csv(path),"normal" if path.stem=="traffic" else "0"),path.with_suffix(".joblib"),compress=3)

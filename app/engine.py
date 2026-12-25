import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from xgboost import XGBClassifier


def prepare(d):
    d = d.copy()
    if "text" in d:
        return (
            d.text.fillna("")
            .str.lower()
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )
    d = d.apply(pd.to_numeric, errors="coerce").replace([np.inf, -np.inf], np.nan)
    if "src_bytes" in d:
        d["volume"] = np.log1p((d.src_bytes + d.dst_bytes).clip(lower=0))
    return d


def fit(frame, normal):
    df = frame.dropna(subset=["label"]).drop_duplicates()
    if "text" in df:
        df = df.drop_duplicates(subset=["text"], keep=False)
    enc = LabelEncoder()
    y = enc.fit_transform(df.label.astype(str))
    X = prepare(df.drop(columns="label"))
    if (
        normal not in enc.classes_
        or len(enc.classes_) < 2
        or pd.Series(y).value_counts().min() < 5
    ):
        raise ValueError("Need five distinct examples per class and the baseline class")
    a, b, c, d = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    transform = (
        TfidfVectorizer(ngram_range=(1, 2), max_features=4000)
        if isinstance(X, pd.Series)
        else make_pipeline(
            SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler()
        )
    )
    A = transform.fit_transform(a)
    B = transform.transform(b)
    scores = {}
    matrices = {}
    models = {}
    for name, m in [
        ("Logistic", LogisticRegression(max_iter=600)),
        ("Forest", RandomForestClassifier(n_estimators=60, random_state=8)),
        (
            "XGBoost",
            XGBClassifier(n_estimators=32, max_depth=4, n_jobs=2, random_state=8),
        ),
    ]:
        m.fit(A, c)
        pred = m.predict(B)
        scores[name] = classification_report(
            d, pred, output_dict=True, zero_division=0
        )["macro avg"]
        matrices[name] = pd.DataFrame(
            confusion_matrix(d, pred), index=enc.classes_, columns=enc.classes_
        )
        models[name] = m
    base = enc.transform([normal])[0]
    iso = IsolationForest(random_state=4, n_estimators=60).fit(A[c == base])
    truth = d != base
    flag = iso.predict(B) == -1
    scores["Isolation (binary)"] = classification_report(
        truth, flag, output_dict=True, zero_division=0
    )["macro avg"]
    matrices["Isolation (binary)"] = pd.DataFrame(confusion_matrix(truth, flag))
    return transform, models, iso, enc, base, scores, matrices


def predict(data, bundle):
    transform, models, iso, enc, base, _, _ = bundle
    x = transform.transform(prepare(data))
    m = models["XGBoost"]
    prob = m.predict_proba(x)[0]
    import xgboost as xgb

    values = m.get_booster().predict(xgb.DMatrix(x), pred_contribs=True)[0]
    if values.ndim == 2:
        values = values[prob.argmax()]
    strengths = pd.Series(values[:-1], index=transform.get_feature_names_out())
    strengths = strengths.loc[strengths.abs().nlargest(6).index]
    return (
        dict(
            category=str(enc.classes_[prob.argmax()]),
            risk=round(float(1 - prob[base]), 4),
            anomaly=bool(iso.predict(x)[0] == -1),
        ),
        strengths,
    )

from contextlib import closing
import numpy as np

cyber = False
from dashboard import *
from engine import fit, predict
import re

start("Threat monitor" if cyber else "Commerce risk lab")
if cyber:
    st.info("Historical KDD Cup 1999 subset · offline defensive research only")
    name = "traffic"
else:
    st.warning(
        "Synthetic teaching data · uncalibrated scores, unsuitable for enforcement"
    )
    name = st.radio("Dataset", ["reviews", "transactions"], horizontal=True)
df = pd.read_csv(name + ".csv")
upload = None if PUBLIC else st.file_uploader(
    "Optional authorized labelled CSV · " + ", ".join(df.columns), type="csv"
)
if upload:
    try:
        df = pd.read_csv(upload, nrows=30001)[df.columns]
        if name == "reviews":
            df["text"] = df.text.fillna("").astype(str)
            df = df[df.text.str.strip().ne("")]
        else:
            for col in df.columns[:-1]:
                df[col] = pd.to_numeric(df[col], errors="coerce").replace(
                    [float("inf"), float("-inf")], float("nan")
                )
                if df[col].isna().all():
                    raise ValueError()
        if not cyber and set(df.label.dropna().astype(str)) != {"0", "1"}:
            raise ValueError()
        if len(df) > 30000 or df.label.nunique() > 30:
            raise ValueError()
    except Exception:
        st.error("Invalid schema, or exceeds 30,000 rows / 30 labels")
        st.stop()


@st.cache_resource
def train(data):
    return fit(data, "normal" if cyber else "0")


try:
    if PUBLIC:
        import joblib
        @st.cache_resource
        def shipped(kind):
            return joblib.load(kind+".joblib")
        bundle=shipped(name)
    else:
        bundle=train(df)
except ValueError as e:
    st.error(str(e))
    st.stop()
st.subheader("Held-out performance · macro averages")
st.dataframe(pd.DataFrame(bundle[-2]).T)
with st.expander("Confusion matrices · actual rows, predicted columns"):
    for k, v in bundle[-1].items():
        st.write(k)
        st.dataframe(v)
st.subheader("Inspect a record")
record = None
with st.form("record"):
    if name == "reviews":
        product = st.text_input("Product", "Sample A")
        text = st.text_area("Review", "Amazing offer buy now")
        row = {"text": text}
    else:
        cols = st.columns(3)
        row = {
            k: cols[i % 3].number_input(
                k, value=float(pd.to_numeric(df[k], errors="coerce").fillna(0).median())
            )
            for i, k in enumerate(df.columns[:-1])
        }
    if st.form_submit_button("Score and log"):
        result, weights = predict(pd.DataFrame([row]), bundle)
        record = dict(dataset=name, **result)
        if name == "reviews":
            from review import signals

            if not text.strip() or not product.strip():
                st.error("Enter a product and review")
                st.stop()
            record.update(product=product.strip(), **signals(text, df.text))
            st.write(
                "Lexicon sentiment is descriptive only. Duplicate check uses the loaded corpus."
            )
            st.write(record)
        st.metric("Suspicious probability estimate", f"{result['risk']:.1%}")
        st.write("Predicted class", result["category"])
        record["alert"] = bool(
            result["risk"] >= 0.5
            or result["anomaly"]
            or record.get("duplicate")
            or record.get("repeated")
        )
        record["evidence"] = {str(k): round(float(v), 5) for k, v in weights.items()}
        record["source"] = "operator CSV" if upload else "bundled sample"
        if record["alert"]:
            st.warning("Flag for human review")
        st.caption(
            "Tree SHAP · raw margin contributions, predicted class for multiclass and class 1 for binary"
        )
        st.bar_chart(weights)
saved=history(record)
if not cyber:
    events=pd.DataFrame(saved)
    if "product" in events:
        from review import trust
        st.write("Product trust proxy · 100 × (1 − mean review risk)")
        st.dataframe(trust(events))

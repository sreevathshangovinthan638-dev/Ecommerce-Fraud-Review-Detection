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
upload = st.file_uploader(
    "Optional authorized labelled CSV · " + ", ".join(df.columns), type="csv"
)
if upload:
    try:
        df = pd.read_csv(upload, nrows=30001)[df.columns]
        if len(df) > 30000 or df.label.nunique() > 30:
            raise ValueError()
    except Exception:
        st.error("Invalid schema, or exceeds 30,000 rows / 30 labels")
        st.stop()


@st.cache_resource
def train(data):
    return fit(data, "normal" if cyber else "0")


try:
    bundle = train(df)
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
            k: cols[i % 3].number_input(k, value=float(df[k].median()))
            for i, k in enumerate(df.columns[:-1])
        }
    if st.form_submit_button("Score and log"):
        result, weights = predict(pd.DataFrame([row]), bundle)
        record = dict(dataset=name, **result)
        if name == "reviews":
            clean = " ".join(text.lower().split())
            duplicate = clean in set(df.text.str.lower().str.split().str.join(" "))
            repeated = bool(re.search(r"(\w+)\s+\1\b|!{3}", clean))
            tone = sum(w in clean for w in ["great", "amazing", "good"]) - sum(
                w in clean for w in ["poor", "bad", "broken"]
            )
            record.update(
                product=product,
                duplicate=duplicate,
                repeated=repeated,
                sentiment=["negative", "neutral", "positive"][1 + int(np.sign(tone))],
            )
            st.write(
                "Lexicon sentiment is descriptive only. Duplicate check uses the loaded corpus."
            )
            st.write(record)
        st.metric("Suspicious probability estimate", f"{result['risk']:.1%}")
        st.write("Predicted class", result["category"])
        if (
            result["risk"] >= 0.5
            or result["anomaly"]
            or record.get("duplicate")
            or record.get("repeated")
        ):
            st.warning("Flag for human review")
        st.caption(
            "Tree SHAP · raw margin contributions, predicted class for multiclass and class 1 for binary"
        )
        st.bar_chart(weights)
history(record)
if not cyber:
    with closing(sqlite3.connect("events.sqlite3")) as db, db:
        events = pd.DataFrame(
            [json.loads(d) for d, in db.execute("select data from events")]
        )
        if "product" in events:
            st.write("Product trust proxy · 100 × (1 − mean review risk)")
            st.dataframe((100 * (1 - events.groupby("product").risk.mean())).round(1))

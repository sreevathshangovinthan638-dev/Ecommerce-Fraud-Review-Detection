"""Export trusted local training artifacts for the static dashboard."""
from pathlib import Path
import json
import joblib
import pandas as pd
from sklearn.ensemble._iforest import _average_path_length

data = {}
for path in Path(".").glob("*.joblib"):
    kind = path.stem
    if kind not in ("traffic","reviews","transactions"):
        continue
    df = pd.read_csv(kind+".csv")
    tr,models,iso,enc,baseline,scores,matrices = joblib.load(path)
    learner = json.loads(models["XGBoost"].get_booster().save_raw(raw_format="json"))["learner"]
    forest = learner["gradient_booster"]["model"]
    def node(tree,i=0):
        a,b=tree["left_children"][i],tree["right_children"][i]
        if a<0:
            return tree["split_conditions"][i]
        return [tree["split_indices"][i], tree["split_conditions"][i], tree["default_left"][i],
                tree["sum_hessian"][a]/tree["sum_hessian"][i],node(tree,a),node(tree,b)]
    def isolation(t,i=0):
        if t.children_left[i]<0:
            return float(_average_path_length([t.n_node_samples[i]])[0])
        return [int(t.feature[i]),float(t.threshold[i]),isolation(t,t.children_left[i]),isolation(t,t.children_right[i])]
    d=dict(features=tr.get_feature_names_out().tolist(),labels=enc.classes_.tolist(),base=int(baseline),
           bias=json.loads(learner["learner_model_param"]["base_score"]),
           trees=list(zip(forest["tree_info"],map(node,forest["trees"]))),
           isolation=[isolation(m.tree_) for m in iso.estimators_],
           norm=float(_average_path_length([iso.max_samples_])[0]),offset=float(iso.offset_),
           scores=scores,matrices={k:v.to_dict("records") for k,v in matrices.items()})
    if kind=="reviews":
        d.update(idf=tr.idf_.tolist(),corpus=sorted({" ".join(t.casefold().split()) for t in df.text}))
    else:
        d.update(mean=tr[-1].mean_.tolist(),scale=tr[-1].scale_.tolist(),defaults=df.drop(columns="label").median().to_dict())
    data[kind]=d
Path("../pages/model.js").write_text("const models="+json.dumps(data,allow_nan=False,separators=(",",":"))+";\n",encoding="utf8")

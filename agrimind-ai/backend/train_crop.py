"""Train the crop-recommendation model.   python train_crop.py            (reference data)
                                          python train_crop.py --csv data/Crop_recommendation.csv   (Kaggle dataset; columns N,P,K,temperature,humidity,ph,rainfall,label)"""
import argparse, json, joblib, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, f1_score
from app import synth

ap = argparse.ArgumentParser(); ap.add_argument("--csv"); a = ap.parse_args()
if a.csv: df = pd.read_csv(a.csv); source = f"Real dataset: {a.csv}"
else: df = synth.crop_data(); source = "REFERENCE data (generated from typical crop requirement ranges) - not a real field dataset"
F = synth.FEATURES; le = LabelEncoder().fit(df["label"]); y = le.transform(df["label"]); X = df[F]
Xtr, Xtmp, ytr, ytmp = train_test_split(X, y, test_size=.4, stratify=y, random_state=0)
Xva, Xte, yva, yte = train_test_split(Xtmp, ytmp, test_size=.5, stratify=ytmp, random_state=0)
models = {"Random Forest": RandomForestClassifier(100, min_samples_leaf=3, random_state=0, n_jobs=-1), "Hist Gradient Boosting": HistGradientBoostingClassifier(random_state=0)}
try:
    from xgboost import XGBClassifier; models["XGBoost"] = XGBClassifier(n_estimators=200, max_depth=5, learning_rate=.1, n_jobs=-1, random_state=0)
except Exception: pass
res = {}
for n, m in models.items():
    m.fit(Xtr, ytr); res[n] = accuracy_score(yva, m.predict(Xva)); print(f"{n}: validation accuracy {res[n]:.4f}")
best = max(res, key=res.get); m = models[best]; P = m.predict_proba(Xte); top3 = np.mean([yte[i] in np.argsort(P[i])[-3:] for i in range(len(yte))])
tr = Xtr.copy(); tr["label"] = le.inverse_transform(ytr); prof = {}
for c, g in tr.groupby("label"):
    prof[c] = {f: {"mean": float(g[f].mean()), "std": float(g[f].std() or 1e-6), "p10": float(g[f].quantile(.1)), "p90": float(g[f].quantile(.9))} for f in F}
meta = {"source": source, "selected_model": best, "selection": "best validation accuracy", "validation_accuracy": res, "test_accuracy": float(accuracy_score(yte, m.predict(Xte))),
        "test_top3_accuracy": float(top3), "test_macro_f1": float(f1_score(yte, m.predict(Xte), average="macro")), "n_train": len(Xtr), "n_val": len(Xva), "n_test": len(Xte), "n_classes": len(le.classes_)}
joblib.dump({"model": m, "classes": list(le.classes_), "features": F, "profiles": prof, "meta": meta}, "models/crop_bundle.joblib"); json.dump(meta, open("models/crop_metrics.json", "w"), indent=1); print(json.dumps(meta, indent=1))

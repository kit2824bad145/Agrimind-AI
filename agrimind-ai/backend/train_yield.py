"""Train the yield model.  python train_yield.py   |   python train_yield.py --csv data/yield.csv
CSV columns required: crop, rainfall, temperature, N, P, K, ph, yield_t_ha  (yield in tonnes per hectare)"""
import argparse, json, joblib, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import r2_score, mean_absolute_error
from app import synth

ap = argparse.ArgumentParser(); ap.add_argument("--csv"); a = ap.parse_args()
if a.csv: df = pd.read_csv(a.csv); source = f"Real dataset: {a.csv}"
else: df = synth.yield_data(); source = "REFERENCE data (generated from typical agronomic response curves) - not real farm records"
F = ["crop", "rainfall", "temperature", "N", "P", "K", "ph"]; X, y = df[F], df["yield_t_ha"]
Xtr, Xtmp, ytr, ytmp = train_test_split(X, y, test_size=.4, random_state=0); Xva, Xte, yva, yte = train_test_split(Xtmp, ytmp, test_size=.5, random_state=0)
pre = lambda: ColumnTransformer([("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["crop"])], remainder="passthrough")
models = {"Random Forest": RandomForestRegressor(200, min_samples_leaf=3, max_depth=18, random_state=0, n_jobs=-1), "Hist Gradient Boosting": HistGradientBoostingRegressor(max_iter=400, learning_rate=.06, random_state=0)}
try:
    from xgboost import XGBRegressor; models["XGBoost"] = XGBRegressor(n_estimators=400, max_depth=6, learning_rate=.05, n_jobs=-1, random_state=0)
except Exception: pass
pipes, val = {}, {}
for n, m in models.items():
    p = Pipeline([("pre", pre()), ("m", m)]).fit(Xtr, ytr); pipes[n] = p; val[n] = float(mean_absolute_error(yva, p.predict(Xva))); print(f"{n}: validation MAE {val[n]:.4f}")
best = min(val, key=val.get); p = pipes[best]; pr = p.predict(Xte); ratio = np.clip(yte.values / np.maximum(pr, 1e-6), .2, 3)
meta = {"source": source, "selected_model": best, "selection": "lowest validation MAE", "validation_mae": val, "test_r2": float(r2_score(yte, pr)), "test_mae_t_ha": float(mean_absolute_error(yte, pr)),
        "ratio_p10": float(np.quantile(ratio, .1)), "ratio_p90": float(np.quantile(ratio, .9)), "n_train": len(Xtr), "n_val": len(Xva), "n_test": len(Xte)}
joblib.dump({"pipeline": p, "features": F, "crops": sorted(df["crop"].unique()), "ref_avg": df.groupby("crop")["yield_t_ha"].median().to_dict(), "meta": meta}, "models/yield_bundle.joblib")
json.dump(meta, open("models/yield_metrics.json", "w"), indent=1); print(json.dumps(meta, indent=1))

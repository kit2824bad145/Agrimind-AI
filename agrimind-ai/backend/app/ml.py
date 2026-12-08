import os, json, joblib, numpy as np, pandas as pd
D = os.getenv("MODEL_DIR", "models")
def _load(n):
    try: return joblib.load(f"{D}/{n}.joblib")
    except Exception as e: print(f"[warn] {n} not loaded: {e}"); return None
CROP = _load("crop_bundle"); YIELD = _load("yield_bundle")
NAMES = {"N": ("Nitrogen", ""), "P": ("Phosphorus", ""), "K": ("Potassium", ""), "temperature": ("Temperature", " °C"), "humidity": ("Humidity", " %"), "ph": ("Soil pH", ""), "rainfall": ("Rainfall", " mm")}

def recommend(inp):
    if not CROP: raise RuntimeError("Crop model missing. Run: python train_crop.py")
    X = pd.DataFrame([{"N": inp["n"], "P": inp["p"], "K": inp["k"], "temperature": inp["temperature"], "humidity": inp["humidity"], "ph": inp["ph"], "rainfall": inp["rainfall"]}])[CROP["features"]]
    pr = CROP["model"].predict_proba(X)[0]; out = []
    for i in np.argsort(pr)[::-1][:3]:
        crop = CROP["classes"][i]; pf = CROP["profiles"][crop]; reasons = []
        for f in CROP["features"]:
            v = float(X[f].iloc[0]); s = pf[f]; z = (v - s["mean"]) / s["std"]; nm, u = NAMES[f]
            st = "ideal" if s["p10"] <= v <= s["p90"] else "acceptable" if abs(z) <= 2 else "outside"
            rng = f"{s['p10']:.1f}–{s['p90']:.1f}{u}"
            msg = {"ideal": f"{nm} {v:g}{u} is within the typical range for {crop} ({rng}).", "acceptable": f"{nm} {v:g}{u} is slightly {'above' if z > 0 else 'below'} the typical range for {crop} ({rng}).",
                   "outside": f"{nm} {v:g}{u} is {'much higher' if z > 0 else 'much lower'} than {crop} usually needs ({rng})."}[st]
            reasons.append({"feature": f, "label": nm, "status": st, "value": v, "ideal": s["mean"], "range": [s["p10"], s["p90"]], "message": msg})
        out.append({"crop": crop, "probability": float(pr[i]), "reasons": reasons})
    return {"top3": out, "model": {k: CROP["meta"][k] for k in ("selected_model", "source", "test_accuracy", "test_top3_accuracy")}}

def _y(pipe, row): return float(pipe.predict(pd.DataFrame([row]))[0])

def predict_yield(inp):
    if not YIELD: raise RuntimeError("Yield model missing. Run: python train_yield.py")
    if inp["crop"] not in YIELD["crops"]: raise ValueError(f"Unsupported crop. Choose from: {', '.join(YIELD['crops'])}")
    row = {"crop": inp["crop"], "rainfall": inp["rainfall"], "temperature": inp["temperature"], "N": inp["n"], "P": inp["p"], "K": inp["k"], "ph": inp["ph"]}
    pipe, m = YIELD["pipeline"], YIELD["meta"]; y = max(_y(pipe, row), 0); sens = []
    for f, lab, d, absd in [("rainfall", "Rainfall", .15, False), ("temperature", "Temperature", .15, False), ("N", "Nitrogen", .15, False), ("P", "Phosphorus", .15, False), ("K", "Potassium", .15, False), ("ph", "Soil pH", .5, True)]:
        lo, hi = dict(row), dict(row); step = d if absd else row[f] * d
        lo[f] = row[f] - step; hi[f] = row[f] + step; sens.append({"factor": lab, "minus": _y(pipe, lo) - y, "plus": _y(pipe, hi) - y, "change": "±0.5" if absd else "±15%"})
    a = inp["area_ha"]
    return {"yield_t_ha": y, "range_t_ha": [y * m["ratio_p10"], y * m["ratio_p90"]], "area_ha": a, "production_t": y * a, "production_range_t": [y * m["ratio_p10"] * a, y * m["ratio_p90"] * a],
            "reference_avg_t_ha": YIELD["ref_avg"].get(inp["crop"]), "sensitivity": sens, "model": {k: m[k] for k in ("selected_model", "source", "test_r2", "test_mae_t_ha")}}

def info():
    return {"crop": CROP["meta"] if CROP else None, "yield": YIELD["meta"] if YIELD else None, "crops_yield": YIELD["crops"] if YIELD else [],
            "disease": json.load(open(f"{D}/disease_metrics.json")) if os.path.exists(f"{D}/disease_metrics.json") else None}

import os, io, json
from PIL import Image
from .knowledge import disease_info
D = os.getenv("MODEL_DIR", "models"); _m = None; _names = None
class ModelNotReady(Exception): pass
def _load():
    global _m, _names
    if _m is not None: return
    p = f"{D}/disease_model.keras"
    if not os.path.exists(p): raise ModelNotReady("The disease model is not trained yet. Download the PlantVillage dataset into backend/data/plantvillage and run: python train_disease.py (see README).")
    try: import tensorflow as tf
    except ImportError: raise ModelNotReady("TensorFlow is not installed. Run: pip install -r requirements-disease.txt (Python 3.9–3.12).")
    _m = tf.keras.models.load_model(p); _names = json.load(open(f"{D}/disease_classes.json"))
def predict(data: bytes):
    _load()
    try: img = Image.open(io.BytesIO(data)).convert("RGB").resize((224, 224))
    except Exception: raise ValueError("The file is not a valid image.")
    import numpy as np
    pr = _m.predict(np.expand_dims(np.asarray(img, dtype="float32"), 0), verbose=0)[0]; idx = pr.argsort()[::-1][:3]; top = []
    for i in idx: top.append({"class": _names[i], "confidence": float(pr[i]), **disease_info(_names[i])})
    b = top[0]; b["low_confidence"] = b["confidence"] < 0.6
    return {"best": b, "top3": top, "note": "Retake a clear, close-up photo of a single leaf in daylight." if b["low_confidence"] else None}

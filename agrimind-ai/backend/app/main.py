"""AgriMind AI backend.  Run: python -m uvicorn app.main:app --reload --port 8000"""
import os, json
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, Depends, Header, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from . import ml, soil, weather, chat, disease
from .db import Base, engine, get_db, save, History

Base.metadata.create_all(engine)
app = FastAPI(title="AgriMind AI", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["*"], allow_headers=["*"])
def cid(x_client_id: str = Header("anon")): return x_client_id[:64]


class CropIn(BaseModel):
    n: float = Field(ge=0, le=300); p: float = Field(ge=0, le=300); k: float = Field(ge=0, le=400)
    temperature: float = Field(ge=-5, le=55); humidity: float = Field(ge=0, le=100); ph: float = Field(ge=3, le=10); rainfall: float = Field(ge=0, le=5000)
class YieldIn(BaseModel):
    crop: str; rainfall: float = Field(ge=0, le=6000); temperature: float = Field(ge=-5, le=55)
    n: float = Field(ge=0, le=300); p: float = Field(ge=0, le=300); k: float = Field(ge=0, le=400); ph: float = Field(ge=3, le=10); area_ha: float = Field(gt=0, le=100000)
class SoilIn(BaseModel):
    n: float = Field(ge=0, le=2000); p: float = Field(ge=0, le=500); k: float = Field(ge=0, le=2000); ph: float = Field(ge=3, le=10); oc: float = Field(ge=0, le=10)
    crop: str; area_ha: float = Field(gt=0, le=100000)
class ChatIn(BaseModel):
    message: str = Field(min_length=2, max_length=1000); language: str = Field("en", pattern="^(en|ta)$"); history: list[dict] = []


@app.get("/api/health")
def health(): return {"status": "ok"}

@app.get("/api/meta")
def meta(): return {"yield_crops": ml.info()["crops_yield"], "soil_crops": sorted(soil.DOSE), "llm_configured": bool(os.getenv("ANTHROPIC_API_KEY")), "models": ml.info()}

@app.post("/api/crop/recommend")
def crop_rec(b: CropIn, db: Session = Depends(get_db), c: str = Depends(cid)):
    try: out = ml.recommend(b.model_dump())
    except RuntimeError as e: raise HTTPException(503, str(e))
    out["history_id"] = save(db, c, "crop", b.model_dump(), out); return out

@app.post("/api/yield/predict")
def yield_pred(b: YieldIn, db: Session = Depends(get_db), c: str = Depends(cid)):
    try: out = ml.predict_yield(b.model_dump())
    except RuntimeError as e: raise HTTPException(503, str(e))
    except ValueError as e: raise HTTPException(422, str(e))
    out["crop"] = b.crop; out["history_id"] = save(db, c, "yield", b.model_dump(), out); return out

@app.post("/api/soil/analyze")
def soil_an(b: SoilIn, db: Session = Depends(get_db), c: str = Depends(cid)):
    if b.crop not in soil.DOSE: raise HTTPException(422, f"Crop must be one of: {', '.join(sorted(soil.DOSE))}")
    out = soil.analyze(b.n, b.p, b.k, b.ph, b.oc, b.crop, b.area_ha); out["history_id"] = save(db, c, "soil", b.model_dump(), out); return out

@app.get("/api/weather")
def weather_get(city: str, log: bool = True, db: Session = Depends(get_db), c: str = Depends(cid)):
    if len(city.strip()) < 2: raise HTTPException(422, "Enter a city or village name")
    try: out = weather.fetch(city.strip())
    except ValueError as e: raise HTTPException(404, str(e))
    except ConnectionError as e: raise HTTPException(503, str(e))
    if log: save(db, c, "weather", {"city": city}, {"place": out["place"], "temp": out["current"]["temp"], "alerts": out["alerts"]}); return out

@app.post("/api/disease/detect")
async def detect(file: UploadFile = File(...), db: Session = Depends(get_db), c: str = Depends(cid)):
    data = await file.read()
    if not (file.content_type or "").startswith("image/"): raise HTTPException(415, "Please upload an image file (JPG or PNG).")
    if len(data) > 8 * 1024 * 1024: raise HTTPException(413, "Image is larger than 8 MB.")
    try: out = disease.predict(data)
    except disease.ModelNotReady as e: raise HTTPException(503, str(e))
    except ValueError as e: raise HTTPException(422, str(e))
    b = out["best"]; save(db, c, "disease", {"filename": file.filename}, {"crop": b["crop"], "disease": b["disease"], "confidence": b["confidence"], "healthy": b["healthy"]}); return out

@app.post("/api/chat")
def chat_ep(b: ChatIn, db: Session = Depends(get_db), c: str = Depends(cid)):
    ans, mode = chat.ask(b.message, b.language, b.history); return {"answer": ans, "mode": mode}

@app.get("/api/history")
def history(kind: str = "", db: Session = Depends(get_db), c: str = Depends(cid)):
    q = db.query(History).filter(History.client_id == c)
    if kind: q = q.filter(History.kind == kind)
    return [{"id": h.id, "kind": h.kind, "created": h.created.isoformat(), "inputs": json.loads(h.inputs), "output": json.loads(h.output)} for h in q.order_by(History.id.desc()).limit(200)]

@app.delete("/api/history/{hid}")
def del_history(hid: int, db: Session = Depends(get_db), c: str = Depends(cid)):
    h = db.get(History, hid)
    if not h or h.client_id != c: raise HTTPException(404, "Not found")
    db.delete(h); db.commit(); return {"ok": True}

@app.get("/api/dashboard")
def dashboard(db: Session = Depends(get_db), c: str = Depends(cid)):
    rows = db.query(History).filter(History.client_id == c).order_by(History.id.desc()).all(); latest, counts = {}, {}
    for h in rows:
        counts[h.kind] = counts.get(h.kind, 0) + 1
        if h.kind not in latest: latest[h.kind] = {"id": h.id, "created": h.created.isoformat(), "inputs": json.loads(h.inputs), "output": json.loads(h.output)}
    return {"latest": latest, "counts": counts, "total": len(rows)}

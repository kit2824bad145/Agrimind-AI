# AgriMind AI — Intelligent Agricultural Decision Support System
React + Tailwind + Chart.js frontend · FastAPI backend · scikit-learn / TensorFlow models · SQLite · Open-Meteo weather · optional LLM chatbot (English + Tamil)

**You enter the data → the system computes the result.** Nothing is pre-filled, simulated or auto-generated. The dashboard and history show only your own analyses.

## Run on Windows
1. Install Python 3.10+ and Node 18+.
2. Double-click **setup.bat** (once), then **start.bat**. The browser opens at http://localhost:5173.
   (Mac/Linux: `./setup.sh` then `./start.sh`.) API docs: http://localhost:8000/docs

## Modules and what is real
| Module | Method | Status |
|---|---|---|
| Crop recommendation | Random Forest / HistGB (/XGBoost if installed), top-3 with data-derived reasons | **Works out of the box** (trained on *reference data*, see below) |
| Yield prediction | Gradient-boosting regressor + what-if sensitivity + error-based range | **Works out of the box** (reference data) |
| Soil analysis | Rule-based (Soil Health Card classes) + fertiliser calculation (Urea/DAP/MOP) | Works; not ML |
| Weather assistant | Open-Meteo live forecast (no API key) + rule-based farming alerts | Works with internet |
| Chatbot | Anthropic API (set `ANTHROPIC_API_KEY` in `backend/.env`) — otherwise a small offline knowledge base | LLM needs a key |
| Disease detection | MobileNetV2 CNN | **Needs training**: see below. Until then the app says so — it never fakes a prediction |

## Important honesty notes
- Crop and yield models ship trained on **generated reference data** (typical crop requirement ranges / agronomic response curves) because the public datasets cannot be bundled. Their metrics (`backend/models/*_metrics.json`, shown in the UI) are measured on held-out reference data and **say nothing about real-field accuracy**. For real results retrain on the real datasets: see `backend/data/README.md` (one command each).
- Disease detection: download PlantVillage, `pip install -r requirements-disease.txt`, run `python train_disease.py`. It reports held-out test accuracy in `models/disease_metrics.json`. PlantVillage covers tomato, potato and maize; rice/cotton need extra public datasets.
- N, P, K on the Crop/Yield pages use the scale of the public Crop Recommendation dataset; the Soil page uses real soil-test kg/ha classes. They are different scales on purpose.
- Fertiliser doses are general figures adjusted by soil class — confirm with your local agriculture office. Disease treatments are general guidance.
- The frontend and API routes were written in a sandbox without internet: the ML/soil/weather/knowledge logic was executed and tested; the FastAPI server and React build were **not** run there. Report any error text and it can be fixed quickly.

## Structure
`backend/app` (main, ml, soil, weather, chat, disease, knowledge, db) · `backend/train_*.py` · `backend/models` · `frontend/src/pages` (Dashboard, Disease, Crop, Yield, Soil, Weather, Chat, History)

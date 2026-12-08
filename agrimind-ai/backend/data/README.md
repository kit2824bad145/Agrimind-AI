# Datasets (optional - only needed to retrain on REAL data)
- **Crop recommendation**: Kaggle "Crop Recommendation Dataset" -> save as `Crop_recommendation.csv` (columns N,P,K,temperature,humidity,ph,rainfall,label), then `python train_crop.py --csv data/Crop_recommendation.csv`
- **Yield**: any CSV with columns `crop, rainfall, temperature, N, P, K, ph, yield_t_ha` -> `python train_yield.py --csv data/yield.csv`
- **Disease**: Kaggle "PlantVillage dataset" -> extract so that `data/plantvillage/<Class_name>/*.jpg` exists (e.g. `Tomato___Early_blight`). For rice/cotton add folders named like `Rice___Blast`, `Cotton___Leaf_curl` from other public datasets. Then `pip install -r requirements-disease.txt` and `python train_disease.py --epochs 5 --max-per-class 400`

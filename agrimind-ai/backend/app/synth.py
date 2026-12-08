"""REFERENCE data generators used ONLY when the real public datasets are not supplied.
Crop profiles approximate the typical per-crop condition ranges of the public Kaggle
'Crop Recommendation' dataset. Models trained on this are labelled 'reference data' everywhere in the app."""
import numpy as np, pandas as pd

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]
# crop: N, P, K, temp(C), humidity(%), pH, rainfall(mm)
CROP_PROFILES = {
 "rice": (80, 48, 40, 23.7, 82, 6.4, 236), "maize": (78, 48, 20, 22.4, 65, 6.2, 85), "chickpea": (40, 68, 80, 18.9, 17, 7.3, 80),
 "kidneybeans": (21, 68, 20, 20.1, 22, 5.8, 105), "pigeonpeas": (21, 68, 20, 27.7, 48, 5.8, 150), "mothbeans": (21, 48, 20, 28.2, 53, 6.8, 51),
 "mungbean": (21, 48, 20, 28.5, 85, 6.7, 48), "blackgram": (40, 68, 19, 30, 65, 7.1, 68), "lentil": (19, 68, 19, 24.5, 64, 6.9, 46),
 "pomegranate": (19, 19, 40, 21.8, 90, 6.4, 108), "banana": (100, 82, 50, 27.4, 80, 6.0, 105), "mango": (20, 27, 30, 31.2, 50, 5.8, 95),
 "grapes": (23, 132, 200, 23.8, 82, 6.0, 70), "watermelon": (99, 17, 50, 25.6, 85, 6.5, 50), "muskmelon": (100, 17, 50, 28.7, 92, 6.4, 25),
 "apple": (21, 134, 200, 22.6, 92, 5.9, 113), "orange": (20, 10, 10, 22.8, 92, 7.0, 110), "papaya": (50, 59, 50, 33.7, 92, 6.7, 143),
 "coconut": (22, 17, 31, 27.4, 94, 6.0, 175), "cotton": (118, 46, 20, 24, 80, 6.9, 80), "jute": (78, 46, 40, 25, 80, 6.7, 175), "coffee": (101, 29, 30, 25.5, 58, 6.8, 158)}
LIMITS = [(0, 140), (5, 145), (5, 205), (8, 44), (14, 100), (3.5, 9.5), (20, 300)]


def crop_data(n_per=300, seed=0):
    rng = np.random.default_rng(seed); X, y = [], []
    for crop, mu in CROP_PROFILES.items():
        sd = [max(5, .12 * mu[0]), max(5, .12 * mu[1]), max(5, .12 * mu[2]), 2.5, 5, 0.4, max(10, .18 * mu[6])]
        a = rng.normal(mu, sd, (n_per, 7))
        for j, (lo, hi) in enumerate(LIMITS): a[:, j] = np.clip(a[:, j], lo, hi)
        X.append(a); y += [crop] * n_per
    df = pd.DataFrame(np.vstack(X), columns=FEATURES).round(2); df["label"] = y
    return df.sample(frac=1, random_state=seed).reset_index(drop=True)


# crop: base yield t/ha, rain_opt, rain_sd (season total mm), temp_opt, temp_sd, N, P, K ref, pH opt
YIELD_CROPS = {
 "rice": (2.7, 1200, 400, 26, 4, 90, 45, 40, 6.2), "wheat": (3.2, 450, 200, 20, 4, 100, 50, 40, 6.8), "maize": (3.0, 700, 250, 25, 4, 90, 45, 30, 6.5),
 "cotton": (0.5, 800, 300, 27, 4, 100, 45, 30, 7.0), "sugarcane": (70, 1500, 500, 28, 4, 110, 50, 80, 7.0), "potato": (22, 500, 200, 18, 4, 110, 70, 110, 5.8),
 "tomato": (25, 600, 250, 24, 4, 110, 60, 90, 6.3), "groundnut": (1.8, 600, 250, 27, 4, 30, 45, 40, 6.3), "soybean": (1.1, 700, 250, 26, 4, 30, 50, 40, 6.5),
 "chickpea": (1.0, 400, 200, 21, 4, 40, 60, 30, 7.0), "onion": (17, 600, 250, 22, 4, 80, 50, 70, 6.5), "banana": (35, 1800, 600, 27, 3, 100, 70, 110, 6.5)}


def yield_data(n_per=1200, seed=1):
    rng = np.random.default_rng(seed); rows = []
    for crop, (base, ro, rs, to, ts, nr, pr, kr, pho) in YIELD_CROPS.items():
        rain = np.clip(rng.normal(ro, rs * .9, n_per), 50, None); temp = rng.normal(to, ts * .8, n_per)
        N, P, K = (rng.uniform(.2, 1.8, n_per) * r for r in (nr, pr, kr)); ph = np.clip(rng.normal(pho, .7, n_per), 4, 9)
        g = lambda x, o, s: .4 + .6 * np.exp(-.5 * ((x - o) / s) ** 2)
        nut = lambda x, r: .45 + .55 * np.minimum(x / r, 1) - .08 * np.maximum(0, x / r - 1.8)
        y = base * g(rain, ro, rs) * g(temp, to, ts) * nut(N, nr) * nut(P, pr) * nut(K, kr) * np.clip(1 - .12 * np.abs(ph - pho), .6, 1) * rng.lognormal(0, .08, n_per)
        rows.append(pd.DataFrame({"crop": crop, "rainfall": rain.round(1), "temperature": temp.round(1), "N": N.round(1), "P": P.round(1), "K": K.round(1), "ph": ph.round(2), "yield_t_ha": y.round(3)}))
    return pd.concat(rows).sample(frac=1, random_state=seed).reset_index(drop=True)

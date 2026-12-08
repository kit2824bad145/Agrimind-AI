"""Rule-based soil analysis using Soil Health Card style classes (available nutrients in kg/ha). Not an ML model."""
TH = {"N": (280, 560), "P": (10, 25), "K": (110, 280)}      # low < a <= medium <= b < high
OC = (0.5, 0.75)
# Typical recommended N:P2O5:K2O doses (kg/ha). Approximate general figures - confirm with your local agriculture office.
DOSE = {"rice": (120, 60, 60), "wheat": (120, 60, 40), "maize": (120, 60, 40), "cotton": (120, 60, 60), "tomato": (120, 60, 60), "potato": (180, 80, 100), "sugarcane": (250, 115, 115), "groundnut": (25, 50, 75)}
ADJ = {"low": 1.25, "medium": 1.0, "high": 0.75}
SC = {"low": 40, "medium": 100, "high": 85}
def cls(v, lo, hi): return "low" if v < lo else "high" if v > hi else "medium"

def analyze(n, p, k, ph, oc, crop, area):
    st = {x: cls(v, *TH[x]) for x, v in (("N", n), ("P", p), ("K", k))}; oc_c = cls(oc, *OC)
    if ph < 5.5: phc, phs = "strongly acidic", 40
    elif ph < 6.5: phc, phs = "moderately acidic", 80
    elif ph <= 7.5: phc, phs = "neutral (ideal)", 100
    elif ph <= 8.5: phc, phs = "alkaline", 70
    else: phc, phs = "strongly alkaline", 35
    score = round(0.45 * sum(SC[v] for v in st.values()) / 3 + 0.3 * phs + 0.25 * {"low": 40, "medium": 75, "high": 100}[oc_c])
    adv = []
    names = {"N": "Nitrogen", "P": "Phosphorus", "K": "Potassium"}
    for x in "NPK":
        if st[x] == "low": adv.append(f"{names[x]} is LOW: apply the full recommended dose plus ~25% and split into 2–3 applications.")
        elif st[x] == "high": adv.append(f"{names[x]} is HIGH: reduce the dose by ~25% to avoid waste and nutrient imbalance.")
    if ph < 6.0: adv.append("Soil is acidic: get a lime-requirement test and apply agricultural lime accordingly; mix well and apply a few weeks before sowing.")
    if ph > 8.5: adv.append("Soil is strongly alkaline: use gypsum, add organic matter and prefer acid-forming fertilisers like ammonium sulphate.")
    elif ph > 7.5: adv.append("Soil is alkaline: add organic manure and consider gypsum; watch for zinc and iron deficiency.")
    if oc_c == "low": adv.append("Organic carbon is LOW: add 5–10 t/ha farmyard manure or compost, grow green manure (sunhemp/dhaincha) and retain crop residue.")
    if not adv: adv.append("Nutrient levels look balanced. Maintain with the recommended dose, organic manure and crop rotation.")
    N, P, K = DOSE[crop]; dn, dp, dk = N * ADJ[st["N"]], P * ADJ[st["P"]], K * ADJ[st["K"]]
    dap = dp / 0.46; n_from_dap = dap * 0.18; urea = max(dn - n_from_dap, 0) / 0.46; mop = dk / 0.60
    ferts = [{"name": "Urea (46% N)", "kg_ha": urea, "kg_total": urea * area}, {"name": "DAP (18-46-0)", "kg_ha": dap, "kg_total": dap * area}, {"name": "Muriate of Potash (60% K₂O)", "kg_ha": mop, "kg_total": mop * area}]
    return {"status": {"N": st["N"], "P": st["P"], "K": st["K"], "pH": phc, "OC": oc_c}, "values": {"N": n, "P": p, "K": k, "pH": ph, "OC": oc}, "thresholds": TH, "health_score": score,
            "advice": adv, "crop": crop, "area_ha": area, "target_dose_kg_ha": {"N": N, "P2O5": P, "K2O": K}, "adjusted_dose_kg_ha": {"N": dn, "P2O5": dp, "K2O": dk}, "fertilizers": ferts,
            "notes": ["Doses are typical general recommendations adjusted by soil-test class; always confirm with your local agriculture office / soil health card.", "Apply nitrogen in splits; DAP also supplies nitrogen, which is already subtracted from the urea quantity."]}

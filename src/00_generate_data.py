"""
00_generate_data.py
===================
Generates the two synthetic datasets for the case study
"Sensory & Consumer Analytics - RTD Cold Brew Coffee".

ALL DATA HERE IS SYNTHETIC. Brand names, product codes and respondents are
fictional. No client data, company data, or real PII is used anywhere in
this project.

Output
------
data/raw/consumer_survey.csv        30 respondents x 9 variables (4 measurement scales)
data/raw/sensory_panel_ratings.csv  12 panellists x 6 products x 8 attributes (long format)
data/processed/sensory_mean_matrix.csv  mean matrix, 6 products x 8 attributes

Run with:
    python src/00_generate_data.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20240517        # consumer survey seed
PANEL_SEED = 20     # sensory panel seed (kept separate so the two datasets
                       # can be tuned independently without shifting each other)
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

# --------------------------------------------------------------------------
# 1. Consumer survey  (used for Part 1: descriptive statistics per scale,
#    and Part 3: dimensionality reduction on the 3 Likert items)
# --------------------------------------------------------------------------
N_RESP = 30

CITIES = ["Jakarta", "Bandung", "Surabaya", "Medan", "Makassar"]
CITY_P = [0.34, 0.22, 0.20, 0.14, 0.10]

AGE_GROUPS = ["18-24", "25-34", "35-44", "45+"]          # ordinal
AGE_P = [0.30, 0.40, 0.20, 0.10]

FREQ = ["Rarely", "Monthly", "Weekly", "Daily"]           # ordinal
FREQ_P = [0.17, 0.30, 0.36, 0.17]


def make_survey(rng: np.random.Generator) -> pd.DataFrame:
    """The three Likert items are generated from ONE latent factor (brand liking).

    This is deliberate: the structure has to be 1-dimensional so that
    dimensionality reduction (PCA) has a substantive justification rather
    than being a purely technical exercise.
    """
    latent = rng.normal(0.0, 1.0, N_RESP)                 # latent brand liking

    # factor weight per item; the 3rd item (repurchase intent) is deliberately
    # a little weaker, because purchase intent is also driven by price
    loadings = {"taste_liking": 0.86, "aroma_liking": 0.82, "repurchase_intent": 0.71}
    centers = {"taste_liking": 4.05, "aroma_liking": 3.95, "repurchase_intent": 3.80}

    likert = {}
    for item, lam in loadings.items():
        raw = centers[item] + lam * latent + rng.normal(0.0, np.sqrt(1 - lam**2) * 1.05, N_RESP)
        likert[item] = np.clip(np.rint(raw), 1, 5).astype(int)

    df = pd.DataFrame(
        {
            "respondent_id": np.arange(1001, 1001 + N_RESP),
            "city": rng.choice(CITIES, N_RESP, p=CITY_P),
            "age_group": rng.choice(AGE_GROUPS, N_RESP, p=AGE_P),
            "purchase_frequency": rng.choice(FREQ, N_RESP, p=FREQ_P),
            **likert,
            # interval: arbitrary zero, differences meaningful, ratios are not
            "preferred_serving_temp_c": np.round(rng.normal(6.5, 2.4, N_RESP), 1),
            # ratio: absolute zero, ratios meaningful
            "bottles_per_week": np.clip(rng.poisson(3.1, N_RESP), 0, None),
            "monthly_spend_idr": (rng.gamma(shape=3.0, scale=42_000, size=N_RESP) // 1000 * 1000).astype(int),
        }
    )
    return df


# --------------------------------------------------------------------------
# 2. Descriptive sensory panel  (used for Part 5: biplot interpretation)
# --------------------------------------------------------------------------
PRODUCTS = [
    # code,   label,                          role
    ("KRT",  "Kopi Rakata Original",          "Market benchmark"),
    ("NDB",  "Nordbrew Cold Brew",            "Market benchmark"),
    ("SGK",  "Sanggar Kopi Susu",             "Market benchmark"),
    ("V5X1", "Vanilla Oat Cold Brew (V5X1)",  "Client prototype"),
    ("M3D9", "Arabica Sweet Blend (M3D9)",    "Client prototype"),
    ("K7B2", "Single Origin Gayo (K7B2)",     "Client prototype"),
]

ATTRIBUTES = [
    # attribute,           mean intensity (0-10 line scale), extra noise
    ("coffee_aroma",       6.6, 0.00),
    ("coffee_taste",       6.9, 0.00),
    ("bitterness",         5.4, 0.00),
    ("astringency",        4.3, 0.00),
    ("sweetness",          5.8, 0.00),
    ("acidity",            4.7, 0.85),   # deliberately weak structure
    ("smoothness",         6.2, 0.00),
    ("overall_aftertaste", 5.6, 0.00),
]

# The latent structure planted here (rank-2). Rows = products, columns = the 2
# sensory dimensions: dim-1 = "bitter-astringent <-> smooth-aromatic",
# dim-2 = "aftertaste".
PRODUCT_COORDS = np.array(
    [
        [+0.42, -0.54],   # KRT  : extremely bitter & astringent
        [-0.49, -0.05],   # NDB  : smooth & aromatic, low bitterness
        [-0.05, -0.20],   # SGK  : neutral, close to the centre
        [+0.42, +0.40],   # V5X1 : strong aftertaste
        [-0.21, +0.14],   # M3D9 : sweet & smooth
        [-0.29, -0.24],   # K7B2 : strong aroma & coffee taste
    ]
)

ATTRIBUTE_COORDS = np.array(
    [
        [-0.28, -0.32],   # coffee_aroma
        [-0.19, -0.33],   # coffee_taste
        [+0.36, -0.30],   # bitterness
        [+0.40, -0.28],   # astringency
        [-0.03, +0.28],   # sweetness
        [+0.04, +0.03],   # acidity  (barely represented in the first 2 PCs)
        [-0.53, +0.15],   # smoothness (the inverse of bitter-astringent: correct extraction)
        [+0.29, +0.55],   # overall_aftertaste
    ]
)

N_PANELISTS = 12
SIGNAL_SCALE = 6.0        # scales the latent structure up to intensity units
DIM_WEIGHT = (1.45, 0.95) # dim-1 is made dominant so the PC order stays stable
PANELIST_NOISE = 0.55     # variation between trained panellists (small, realistic)
# Characteristic deviation for each product x attribute combination: without
# this the structure is perfectly rank-2 and the correlation matrix fills with
# 1.00 / -1.00 values that never occur in a real sensory panel.
PRODUCT_ATTR_NOISE = 0.42


def make_panel(rng: np.random.Generator) -> pd.DataFrame:
    attr_names = [a[0] for a in ATTRIBUTES]
    mu = np.array([a[1] for a in ATTRIBUTES])
    extra = np.array([a[2] for a in ATTRIBUTES])

    coords = PRODUCT_COORDS - PRODUCT_COORDS.mean(axis=0)          # centre
    coords = coords * np.array(DIM_WEIGHT)
    truth = mu + SIGNAL_SCALE * (coords @ ATTRIBUTE_COORDS.T)      # 6 x 8
    truth = truth + rng.normal(0.0, PRODUCT_ATTR_NOISE, truth.shape)

    rows = []
    for p_idx, (code, label, role) in enumerate(PRODUCTS):
        for panelist in range(1, N_PANELISTS + 1):
            # panellist bias: some panellists consistently rate higher
            bias = rng.normal(0.0, 0.30)
            for a_idx, attr in enumerate(attr_names):
                score = (
                    truth[p_idx, a_idx]
                    + bias
                    + rng.normal(0.0, PANELIST_NOISE)
                    + rng.normal(0.0, extra[a_idx])
                )
                rows.append(
                    {
                        "panelist_id": f"P{panelist:02d}",
                        "product_code": code,
                        "product_label": label,
                        "product_role": role,
                        "attribute": attr,
                        "score": round(float(np.clip(score, 0, 10)), 1),
                    }
                )
    return pd.DataFrame(rows)


def main() -> None:
    rng = np.random.default_rng(SEED)
    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    survey = make_survey(rng)
    survey.to_csv(RAW / "consumer_survey.csv", index=False)

    panel = make_panel(np.random.default_rng(PANEL_SEED))
    panel.to_csv(RAW / "sensory_panel_ratings.csv", index=False)

    mean_matrix = (
        panel.pivot_table(index=["product_code", "product_label", "product_role"],
                          columns="attribute", values="score", aggfunc="mean")
        .reindex(columns=[a[0] for a in ATTRIBUTES])
        .round(2)
        .reset_index()
    )
    # restore the product order as defined above, rather than alphabetical
    order = {code: i for i, (code, _, _) in enumerate(PRODUCTS)}
    mean_matrix = (
        mean_matrix.assign(_o=mean_matrix["product_code"].map(order))
        .sort_values("_o")
        .drop(columns="_o")
    )
    mean_matrix.to_csv(PROCESSED / "sensory_mean_matrix.csv", index=False)

    print(f"consumer_survey.csv        : {survey.shape[0]} rows x {survey.shape[1]} columns")
    print(f"sensory_panel_ratings.csv  : {panel.shape[0]} rows (long format)")
    print(f"sensory_mean_matrix.csv    : {mean_matrix.shape[0]} products x {len(ATTRIBUTES)} attributes")
    print()
    print(mean_matrix.drop(columns=["product_label", "product_role"]).to_string(index=False))


if __name__ == "__main__":
    main()

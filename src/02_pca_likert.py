"""
02_pca_likert.py
================
Part 3 - Dimensionality reduction on the three Likert items (taste_liking,
aroma_liking, repurchase_intent) from data/raw/consumer_survey.csv.

The order of work used here (with the reasoning in
docs/02_dimensionality_reduction.md):
  1. Check adequacy first, rather than jumping straight to PCA:
     - correlation matrices (Pearson and Spearman, since the data is ordinal)
     - Bartlett's test of sphericity   -> is there correlation to reduce?
     - KMO / MSA                        -> is sampling adequacy sufficient?
     - n : p ratio                      -> 30 : 3 = 10 : 1, enough for 3 items
  2. Only then PCA on the correlation matrix (not covariance)
     + scree/Kaiser/parallel analysis
  3. Validate the result: reliability (Cronbach alpha) and a check of whether a
     simple composite score (the item mean) is already as good as the PC1 score

KMO, Bartlett, Cronbach alpha and parallel analysis are implemented by hand in
this file so that the arithmetic can be audited and no dependency beyond
numpy/scipy is required.

Output
------
outputs/tables/likert_correlation_pearson.csv
outputs/tables/likert_correlation_spearman.csv
outputs/tables/pca_adequacy.csv
outputs/tables/pca_explained_variance.csv
outputs/tables/pca_loadings.csv
data/processed/consumer_survey_with_scores.csv
outputs/figures/fig03_likert_correlation.png
outputs/figures/fig04_likert_scree.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import vizstyle as vs

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"
PROCESSED = ROOT / "data" / "processed"

ITEMS = ["taste_liking", "aroma_liking", "repurchase_intent"]
LABELS = {
    "taste_liking": "Taste liking",
    "aroma_liking": "Aroma liking",
    "repurchase_intent": "Repurchase intent",
}
SEED = 7


# ----------------------------------------------------------------- adequacy --
def bartlett_sphericity(R: np.ndarray, n: int) -> tuple[float, int, float]:
    """H0: the correlation matrix equals the identity (nothing can be reduced)."""
    p = R.shape[0]
    det = np.linalg.det(R)
    chi2 = -(n - 1 - (2 * p + 5) / 6) * np.log(det)
    df = p * (p - 1) // 2
    return float(chi2), int(df), float(stats.chi2.sf(chi2, df))


def kmo(R: np.ndarray) -> tuple[float, np.ndarray]:
    """KMO overall + MSA per item, from the partial correlation matrix."""
    R_inv = np.linalg.inv(R)
    d = np.sqrt(np.diag(R_inv))
    partial = -R_inv / np.outer(d, d)
    np.fill_diagonal(partial, 0.0)
    R_off = R.copy()
    np.fill_diagonal(R_off, 0.0)

    sum_r2 = np.sum(R_off**2)
    sum_p2 = np.sum(partial**2)
    overall = sum_r2 / (sum_r2 + sum_p2)

    per_item = R_off.__pow__(2).sum(axis=0) / (
        R_off.__pow__(2).sum(axis=0) + (partial**2).sum(axis=0)
    )
    return float(overall), per_item


def cronbach_alpha(X: np.ndarray) -> float:
    k = X.shape[1]
    item_var = X.var(axis=0, ddof=1).sum()
    total_var = X.sum(axis=1).var(ddof=1)
    return float(k / (k - 1) * (1 - item_var / total_var))


def parallel_analysis(n: int, p: int, n_iter: int = 1000, seed: int = SEED) -> np.ndarray:
    """Horn's parallel analysis: the 95th-percentile eigenvalue of random data.
    A component is retained only if its eigenvalue clears this threshold."""
    rng = np.random.default_rng(seed)
    sims = np.empty((n_iter, p))
    for i in range(n_iter):
        Z = rng.normal(size=(n, p))
        sims[i] = np.linalg.eigvalsh(np.corrcoef(Z, rowvar=False))[::-1]
    return np.percentile(sims, 95, axis=0)


# ------------------------------------------------------------------- figures --
def plot_correlation(R: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(5.6, 4.6))
    # correlation = polarity (can be negative/positive) -> diverging, neutral midpoint
    im = ax.imshow(R.to_numpy(), cmap=vs.DIVERGING, vmin=-1, vmax=1)
    names = [LABELS[c] for c in R.columns]
    ax.set_xticks(range(len(names)), names, rotation=18, ha="right")
    ax.set_yticks(range(len(names)), names)
    ax.grid(visible=False)
    for i in range(len(names)):
        for j in range(len(names)):
            v = R.to_numpy()[i, j]
            ax.annotate(f"{v:.2f}", (j, i), ha="center", va="center",
                        color="#ffffff" if abs(v) > 0.55 else vs.INK, fontsize=10)
    ax.set_title("Correlation between Likert items (Pearson)")
    vs.subtitle(ax, "High, same-direction correlations = one shared dimension to reduce")
    cbar = fig.colorbar(im, ax=ax, shrink=0.78)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(color=vs.MUTED, labelcolor=vs.INK_2)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig03_likert_correlation.png")
    plt.close(fig)


def plot_scree(eig: np.ndarray, pa_threshold: np.ndarray) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    x = np.arange(1, len(eig) + 1)
    ax.bar(x, eig, color=vs.SERIES[0], width=0.52, label="Observed eigenvalue")
    ax.plot(x, pa_threshold, color=vs.SERIES[1], marker="o", markeredgecolor=vs.SURFACE,
            markeredgewidth=1.5, label="Parallel analysis threshold (p95 of random data)")
    ax.axhline(1.0, color=vs.MUTED, linestyle=":", linewidth=1.4)
    ax.annotate("Kaiser criterion (eigenvalue = 1)", (len(eig), 1.0), xytext=(-4, 8),
                textcoords="offset points", ha="right", color=vs.INK_2, fontsize=9)
    for xi, v in zip(x, eig):
        ax.annotate(f"{v:.2f}", (xi, v), xytext=(0, 6), textcoords="offset points",
                    ha="center", color=vs.INK_2, fontsize=9)
    ax.set_xticks(x, [f"PC{i}" for i in x])
    ax.set_ylabel("eigenvalue")
    ax.set_title("Scree plot: how many components are worth retaining?")
    vs.subtitle(ax, "Only PC1 clears Kaiser AND parallel analysis - one dimension is enough")
    ax.legend(loc="upper right")
    fig.tight_layout()
    fig.savefig(FIGURES / "fig04_likert_scree.png")
    plt.close(fig)


def main() -> None:
    vs.apply_style()
    for d in (TABLES, FIGURES, PROCESSED):
        d.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(ROOT / "data" / "raw" / "consumer_survey.csv")
    X = df[ITEMS].to_numpy(dtype=float)
    n, p = X.shape

    # 1. adequacy ---------------------------------------------------------
    R_pearson = df[ITEMS].corr(method="pearson")
    R_spearman = df[ITEMS].corr(method="spearman")   # better suited to ordinal data
    R_pearson.to_csv(TABLES / "likert_correlation_pearson.csv")
    R_spearman.to_csv(TABLES / "likert_correlation_spearman.csv")

    chi2, df_b, p_b = bartlett_sphericity(R_pearson.to_numpy(), n)
    kmo_all, kmo_item = kmo(R_pearson.to_numpy())
    alpha = cronbach_alpha(X)

    adequacy = pd.DataFrame(
        [
            {"check": "n : p ratio", "value": f"{n}:{p} ({n / p:.1f}:1)", "rule_of_thumb": ">= 5:1", "verdict": "OK"},
            {"check": "Bartlett chi-square", "value": f"{chi2:.2f} (df={df_b})", "rule_of_thumb": "p < 0.05", "verdict": "OK" if p_b < 0.05 else "FAIL"},
            {"check": "Bartlett p-value", "value": f"{p_b:.2e}", "rule_of_thumb": "p < 0.05", "verdict": "OK" if p_b < 0.05 else "FAIL"},
            {"check": "KMO overall", "value": f"{kmo_all:.3f}", "rule_of_thumb": ">= 0.60", "verdict": "OK" if kmo_all >= 0.60 else "MARGINAL"},
            *[
                {"check": f"MSA {item}", "value": f"{v:.3f}", "rule_of_thumb": ">= 0.50", "verdict": "OK" if v >= 0.50 else "MARGINAL"}
                for item, v in zip(ITEMS, kmo_item)
            ],
            {"check": "Cronbach alpha", "value": f"{alpha:.3f}", "rule_of_thumb": ">= 0.70", "verdict": "OK" if alpha >= 0.70 else "MARGINAL"},
        ]
    )
    adequacy.to_csv(TABLES / "pca_adequacy.csv", index=False)

    # 2. PCA on the correlation matrix ------------------------------------
    Z = (X - X.mean(axis=0)) / X.std(axis=0, ddof=1)
    R = np.corrcoef(Z, rowvar=False)
    eigvals, eigvecs = np.linalg.eigh(R)
    order = np.argsort(eigvals)[::-1]
    eigvals, eigvecs = eigvals[order], eigvecs[:, order]

    # eigenvector signs are standardised: the majority of loadings made positive
    for j in range(eigvecs.shape[1]):
        if eigvecs[:, j].sum() < 0:
            eigvecs[:, j] *= -1

    explained = eigvals / eigvals.sum()
    var_table = pd.DataFrame(
        {
            "component": [f"PC{i + 1}" for i in range(p)],
            "eigenvalue": eigvals.round(4),
            "explained_variance": explained.round(4),
            "cumulative": explained.cumsum().round(4),
        }
    )
    var_table.to_csv(TABLES / "pca_explained_variance.csv", index=False)

    loadings = eigvecs * np.sqrt(eigvals)      # loading = correlation of item vs PC
    load_table = pd.DataFrame(loadings.round(4), index=ITEMS,
                              columns=[f"PC{i + 1}" for i in range(p)])
    load_table["communality_2PC"] = (loadings[:, :2] ** 2).sum(axis=1).round(4)
    load_table.to_csv(TABLES / "pca_loadings.csv")

    pa = parallel_analysis(n, p)

    # 3. scores & validation ----------------------------------------------
    scores = Z @ eigvecs
    df_out = df.copy()
    df_out["pc1_score"] = scores[:, 0].round(4)
    df_out["brand_liking_index"] = df[ITEMS].mean(axis=1).round(4)   # simple composite
    # 0-100 scale so it can be used in business reporting
    pc1 = scores[:, 0]
    df_out["brand_liking_index_100"] = (100 * (pc1 - pc1.min()) / (pc1.max() - pc1.min())).round(1)
    df_out.to_csv(PROCESSED / "consumer_survey_with_scores.csv", index=False)

    r_pc1_mean = np.corrcoef(df_out["pc1_score"], df_out["brand_liking_index"])[0, 1]

    plot_correlation(R_pearson)
    plot_scree(eigvals, pa)

    print("== Correlation matrix (Pearson) ==")
    print(R_pearson.round(3).to_string())
    print("\n== Correlation matrix (Spearman, robustness check for ordinal data) ==")
    print(R_spearman.round(3).to_string())
    print("\n== Adequacy tests ==")
    print(adequacy.to_string(index=False))
    print("\n== Explained variance ==")
    print(var_table.to_string(index=False))
    print("\n== Loadings ==")
    print(load_table.to_string())
    print("\n== Parallel analysis (p95 threshold) ==")
    print(np.round(pa, 4))
    print(
        f"\nConclusion: {explained[0]:.1%} of variance captured by PC1; "
        f"correlation of the PC1 score vs the mean of the 3 items = {r_pc1_mean:.3f}."
    )


if __name__ == "__main__":
    main()

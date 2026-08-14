"""
03_biplot_sensory.py
====================
Part 5 - PCA + biplot on the sensory panel mean matrix
(6 RTD cold brew coffee products x 8 attributes).

Methodological decisions:
- PCA runs on the CORRELATION matrix (columns standardised) rather than
  covariance, so that attributes with a wide intensity range do not
  automatically dominate the first component.
- Attribute arrows are drawn as correlation LOADINGS
  (eigenvector * sqrt(eigenvalue)), so arrow length = how well that attribute is
  represented in the first 2 PCs, and the angle between arrows can be read as
  the correlation between attributes.
- Product scores are used as they are (not rescaled to unit variance) so that
  distances between products on the plot stay proportional to the actual
  sensory differences. The arrow scale factor is purely for display and changes
  neither the direction nor the angle interpretation.

Output
------
outputs/tables/sensory_explained_variance.csv
outputs/tables/sensory_loadings.csv
outputs/tables/sensory_product_scores.csv
outputs/figures/fig05_sensory_biplot.png
outputs/figures/fig06_sensory_heatmap.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import vizstyle as vs

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

ATTR_LABEL = {
    "coffee_aroma": "Coffee Aroma",
    "coffee_taste": "Coffee Taste",
    "bitterness": "Bitterness",
    "astringency": "Astringency",
    "sweetness": "Sweetness",
    "acidity": "Acidity",
    "smoothness": "Smoothness",
    "overall_aftertaste": "Overall Aftertaste",
}

# label offsets (in points) to stop them overlapping; tuned by hand after
# looking at the rendered result
ATTR_OFFSET = {
    "coffee_aroma": (-6, -12),
    "coffee_taste": (4, -12),
    "bitterness": (6, -10),
    "astringency": (6, 4),
    "sweetness": (6, 6),
    "acidity": (8, -4),
    "smoothness": (-6, 8),
    "overall_aftertaste": (6, 4),
}
PRODUCT_OFFSET = {
    "KRT": (8, -6),
    "NDB": (-8, -14),
    "SGK": (8, -12),
    "V5X1": (-10, 10),
    "M3D9": (-8, 8),
    "K7B2": (-8, -14),
}


def load_matrix() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "processed" / "sensory_mean_matrix.csv")
    return df


def run_pca(matrix: np.ndarray) -> dict:
    Z = (matrix - matrix.mean(axis=0)) / matrix.std(axis=0, ddof=1)
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    n = matrix.shape[0]
    eigvals = (S**2) / (n - 1)

    # component signs are standardised so the plot orientation is stable across
    # runs: PC1 made positive toward bitterness, PC2 positive toward aftertaste
    return {"Z": Z, "U": U, "S": S, "V": Vt.T, "eigvals": eigvals,
            "explained": eigvals / eigvals.sum()}


def orient(pca: dict, attributes: list[str]) -> dict:
    """Reflect components so the plot orientation is consistent & easy to read."""
    V = pca["V"].copy()
    U = pca["U"].copy()
    i_bitter = attributes.index("bitterness")
    i_after = attributes.index("overall_aftertaste")
    if V[i_bitter, 0] < 0:
        V[:, 0] *= -1
        U[:, 0] *= -1
    if V[i_after, 1] < 0:
        V[:, 1] *= -1
        U[:, 1] *= -1
    pca["V"], pca["U"] = V, U
    return pca


def plot_biplot(df: pd.DataFrame, pca: dict, attributes: list[str]) -> None:
    scores = pca["U"][:, :2] * pca["S"][:2] / np.sqrt(len(df) - 1)
    loadings = pca["V"][:, :2] * np.sqrt(pca["eigvals"][:2])
    exp = pca["explained"]

    # scale factor: match the arrow range to the score range (display only)
    arrow_scale = 0.92 * np.abs(scores).max() / np.abs(loadings).max()

    fig, ax = plt.subplots(figsize=(9.6, 7.2))
    ax.grid(visible=False)
    ax.axhline(0, color=vs.AXIS, linewidth=1.0, zorder=1)
    ax.axvline(0, color=vs.AXIS, linewidth=1.0, zorder=1)

    # --- attribute arrows: chrome, not a coloured series ---
    for i, attr in enumerate(attributes):
        x, y = loadings[i] * arrow_scale
        ax.annotate("", xy=(x, y), xytext=(0, 0),
                    arrowprops={"arrowstyle": "-|>", "color": vs.VECTOR,
                                "linewidth": 1.6, "shrinkA": 0, "shrinkB": 0,
                                "mutation_scale": 12}, zorder=2)
        dx, dy = ATTR_OFFSET[attr]
        ax.annotate(ATTR_LABEL[attr], (x, y), xytext=(dx, dy),
                    textcoords="offset points", color=vs.INK, fontsize=9.5,
                    fontweight="medium",
                    ha="left" if dx >= 0 else "right", zorder=4)

    # --- products: identity carried by 2 categorical slots + direct labels ---
    roles = {"Market benchmark": vs.BENCHMARK, "Client prototype": vs.PROTOTYPE}
    markers = {"Market benchmark": "o", "Client prototype": "s"}
    for role, color in roles.items():
        sel = df["product_role"] == role
        ax.scatter(scores[sel.to_numpy(), 0], scores[sel.to_numpy(), 1],
                   s=110, color=color, marker=markers[role],
                   edgecolor=vs.SURFACE, linewidth=2.0, zorder=3, label=role)

    for i, row in df.reset_index(drop=True).iterrows():
        dx, dy = PRODUCT_OFFSET[row["product_code"]]
        color = roles[row["product_role"]]
        ax.annotate(row["product_label"], (scores[i, 0], scores[i, 1]),
                    xytext=(dx, dy), textcoords="offset points", color=color,
                    fontsize=10, fontweight="semibold",
                    ha="left" if dx >= 0 else "right", zorder=4)

    # Axis names are read off the loadings table
    # (outputs/tables/sensory_loadings.csv) rather than guessed: PC1 is polarised
    # smoothness/aroma vs astringency/acidity, PC2 is polarised sweetness vs
    # bitterness/coffee taste.
    ax.set_xlabel(f"PC1 - {exp[0]:.1%} variance   (smooth & aromatic  ←→  astringent, bitter, acidic)")
    ax.set_ylabel(f"PC2 - {exp[1]:.1%} variance   (bitter, coffee-forward  ←→  sweet, long aftertaste)")
    ax.set_title("PCA biplot: sensory positioning map of 6 RTD cold brew coffees")
    vs.subtitle(
        ax,
        f"{exp[0] + exp[1]:.1%} of total variance on 2 components  |  "
        "arrows = sensory attributes, markers = products",
    )
    ax.legend(loc="lower left", handletextpad=0.4)

    lim = 1.18 * max(np.abs(scores).max(), np.abs(loadings * arrow_scale).max())
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim * 0.86, lim * 0.86)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)

    fig.tight_layout()
    fig.savefig(FIGURES / "fig05_sensory_biplot.png")
    plt.close(fig)
    return scores, loadings


def plot_heatmap(df: pd.DataFrame, attributes: list[str]) -> None:
    """Companion to the biplot: the raw values, so the numbers stay readable."""
    M = df[attributes].to_numpy()
    fig, ax = plt.subplots(figsize=(9.0, 4.4))
    im = ax.imshow(M, cmap=vs.SEQ_BLUE, aspect="auto", vmin=3, vmax=8.5)
    ax.set_xticks(range(len(attributes)), [ATTR_LABEL[a] for a in attributes],
                  rotation=22, ha="right")
    ax.set_yticks(range(len(df)), df["product_code"].tolist())
    ax.grid(visible=False)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            ax.annotate(f"{M[i, j]:.1f}", (j, i), ha="center", va="center",
                        color="#ffffff" if M[i, j] > 6.3 else vs.INK, fontsize=9)
    ax.set_title("Mean panel score per product x attribute (0-10 line scale)")
    vs.subtitle(ax, "The numbers behind the biplot - magnitude, single hue light to dark")
    cbar = fig.colorbar(im, ax=ax, shrink=0.85)
    cbar.outline.set_visible(False)
    cbar.ax.tick_params(color=vs.MUTED, labelcolor=vs.INK_2)
    fig.tight_layout()
    fig.savefig(FIGURES / "fig06_sensory_heatmap.png")
    plt.close(fig)


def main() -> None:
    vs.apply_style()
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)

    df = load_matrix()
    attributes = [c for c in df.columns if c in ATTR_LABEL]
    pca = orient(run_pca(df[attributes].to_numpy(dtype=float)), attributes)

    scores, loadings = plot_biplot(df, pca, attributes)
    plot_heatmap(df, attributes)

    n_comp = len(pca["eigvals"])
    var_table = pd.DataFrame(
        {
            "component": [f"PC{i + 1}" for i in range(n_comp)],
            "eigenvalue": pca["eigvals"].round(4),
            "explained_variance": pca["explained"].round(4),
            "cumulative": pca["explained"].cumsum().round(4),
        }
    )
    var_table.to_csv(TABLES / "sensory_explained_variance.csv", index=False)

    load_full = pca["V"] * np.sqrt(pca["eigvals"])
    load_table = pd.DataFrame(
        load_full[:, :3].round(4), index=[ATTR_LABEL[a] for a in attributes],
        columns=["PC1", "PC2", "PC3"],
    )
    load_table["communality_2PC"] = (load_full[:, :2] ** 2).sum(axis=1).round(4)
    load_table["arrow_length_2PC"] = np.sqrt((load_full[:, :2] ** 2).sum(axis=1)).round(4)
    load_table.to_csv(TABLES / "sensory_loadings.csv")

    score_table = df[["product_code", "product_label", "product_role"]].copy()
    score_table["PC1"] = scores[:, 0].round(4)
    score_table["PC2"] = scores[:, 1].round(4)
    score_table.to_csv(TABLES / "sensory_product_scores.csv", index=False)

    print("== Explained variance ==")
    print(var_table.to_string(index=False))
    print("\n== Attribute loadings (correlation of attribute vs component) ==")
    print(load_table.to_string())
    print("\n== Product scores ==")
    print(score_table.to_string(index=False))

    # angles between arrows -> correlations between attributes, useful for the narrative
    print("\n== Correlations between attributes (from the data, to check the biplot narrative) ==")
    print(df[attributes].corr().round(2).to_string())


if __name__ == "__main__":
    main()

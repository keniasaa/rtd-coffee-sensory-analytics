"""
01_descriptive_stats.py
=======================
Part 1 - The descriptive statistics appropriate to each measurement scale.

Not merely theory: every claim in docs/01_conceptual_answers.md is computed
here directly from data/raw/consumer_survey.csv, so that WHAT changes when the
wrong statistic is chosen for a scale is actually visible.

Output
------
outputs/tables/desc_nominal.csv
outputs/tables/desc_ordinal.csv
outputs/tables/desc_interval_ratio.csv
outputs/figures/fig01_nominal_ordinal.png
outputs/figures/fig02_ratio_distribution.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import vizstyle as vs

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "outputs" / "tables"
FIGURES = ROOT / "outputs" / "figures"

AGE_ORDER = ["18-24", "25-34", "35-44", "45+"]
FREQ_ORDER = ["Rarely", "Monthly", "Weekly", "Daily"]
LIKERT_ITEMS = ["taste_liking", "aroma_liking", "repurchase_intent"]


def load() -> pd.DataFrame:
    df = pd.read_csv(ROOT / "data" / "raw" / "consumer_survey.csv")
    df["age_group"] = pd.Categorical(df["age_group"], categories=AGE_ORDER, ordered=True)
    df["purchase_frequency"] = pd.Categorical(df["purchase_frequency"], categories=FREQ_ORDER, ordered=True)
    return df


# --------------------------------------------------------------------------
# NOMINAL - only frequency, proportion and the mode carry meaning
# --------------------------------------------------------------------------
def describe_nominal(df: pd.DataFrame) -> pd.DataFrame:
    counts = df["city"].value_counts()
    out = pd.DataFrame(
        {
            "category": counts.index,
            "n": counts.to_numpy(),
            "proportion": (counts / len(df)).round(3).to_numpy(),
        }
    )
    return out


# --------------------------------------------------------------------------
# ORDINAL - median, mode, quartiles/IQR; the mean is NOT valid on this scale
# --------------------------------------------------------------------------
def describe_ordinal(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col, order in [("age_group", AGE_ORDER), ("purchase_frequency", FREQ_ORDER)]:
        codes = df[col].cat.codes                      # 0..k-1, for ordering only
        rows.append(
            {
                "variable": col,
                "mode": df[col].mode().iloc[0],
                "median": order[int(np.median(codes))],
                "q1": order[int(np.percentile(codes, 25))],
                "q3": order[int(np.percentile(codes, 75))],
                "iqr_in_steps": float(np.percentile(codes, 75) - np.percentile(codes, 25)),
                "n_categories": len(order),
            }
        )
    for item in LIKERT_ITEMS:
        s = df[item]
        rows.append(
            {
                "variable": item,
                "mode": s.mode().iloc[0],
                "median": s.median(),
                "q1": s.quantile(0.25),
                "q3": s.quantile(0.75),
                "iqr_in_steps": float(s.quantile(0.75) - s.quantile(0.25)),
                "n_categories": 5,
            }
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# INTERVAL vs RATIO - both admit mean/sd; only RATIO admits the CV & ratios
# --------------------------------------------------------------------------
def describe_interval_ratio(df: pd.DataFrame) -> pd.DataFrame:
    spec = [
        ("preferred_serving_temp_c", "interval"),
        ("bottles_per_week", "ratio"),
        ("monthly_spend_idr", "ratio"),
    ]
    rows = []
    for col, scale in spec:
        s = df[col].astype(float)
        mean, sd = s.mean(), s.std(ddof=1)
        rows.append(
            {
                "variable": col,
                "scale": scale,
                "mean": round(mean, 2),
                "median": round(s.median(), 2),
                "sd": round(sd, 2),
                "variance": round(s.var(ddof=1), 2),
                "range": round(s.max() - s.min(), 2),
                # the CV is only meaningful with an absolute zero -> ratio only
                "cv_percent": round(sd / mean * 100, 1) if scale == "ratio" else np.nan,
                "skewness": round(s.skew(), 2),
                "kurtosis_excess": round(s.kurt(), 2),
            }
        )
    return pd.DataFrame(rows)


def plot_categorical(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))

    # nominal: sort by frequency, since the categories have no intrinsic order
    counts = df["city"].value_counts()
    ax = axes[0]
    ax.barh(counts.index[::-1], counts.to_numpy()[::-1], color=vs.SERIES[0], height=0.62)
    ax.set_title("Nominal: city of residence")
    vs.subtitle(ax, "Sorted by frequency - nominal categories carry no intrinsic order")
    ax.grid(axis="x")
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("number of respondents")
    for y, v in enumerate(counts.to_numpy()[::-1]):
        ax.annotate(str(v), (v, y), xytext=(5, 0), textcoords="offset points",
                    va="center", color=vs.INK_2, fontsize=9)

    # ordinal: the category order MUST be preserved
    ax = axes[1]
    freq = df["purchase_frequency"].value_counts().reindex(FREQ_ORDER)
    ax.bar(FREQ_ORDER, freq.to_numpy(), color=vs.SERIES[1], width=0.6)
    med = df["purchase_frequency"].cat.codes.median()
    ax.axvline(med, color=vs.INK_2, linestyle="--", linewidth=1.4)
    ax.annotate(f"median = {FREQ_ORDER[int(med)]}", (med, ax.get_ylim()[1] * 0.92),
                xytext=(8, 0), textcoords="offset points", color=vs.INK_2, fontsize=9)
    ax.set_title("Ordinal: purchase frequency")
    vs.subtitle(ax, "Category order preserved; central tendency read from the median")
    ax.set_ylabel("number of respondents")

    fig.tight_layout()
    fig.savefig(FIGURES / "fig01_nominal_ordinal.png")
    plt.close(fig)


def plot_ratio(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))

    spend = df["monthly_spend_idr"] / 1000
    ax = axes[0]
    ax.hist(spend, bins=8, color=vs.SERIES[0], edgecolor=vs.SURFACE, linewidth=1.2)
    ax.axvline(spend.mean(), color=vs.INK, linewidth=1.6)
    ax.axvline(spend.median(), color=vs.SERIES[1], linewidth=1.6, linestyle="--")
    ax.annotate(f"mean {spend.mean():.0f}k", (spend.mean(), ax.get_ylim()[1] * 0.93),
                xytext=(6, 0), textcoords="offset points", color=vs.INK, fontsize=9)
    ax.annotate(f"median {spend.median():.0f}k", (spend.median(), ax.get_ylim()[1] * 0.78),
                xytext=(6, 0), textcoords="offset points", color=vs.SERIES[1], fontsize=9)
    ax.set_title("Ratio: monthly RTD coffee spend")
    vs.subtitle(ax, "Right-skewed - the mean is pulled up by heavy spenders")
    ax.set_xlabel("thousand IDR per month")
    ax.set_ylabel("number of respondents")

    ax = axes[1]
    data = [df["bottles_per_week"].astype(float), df["preferred_serving_temp_c"].astype(float)]
    bp = ax.boxplot(data, tick_labels=["bottles/week\n(ratio)", "serving temp °C\n(interval)"],
                    widths=0.45, patch_artist=True, medianprops={"color": vs.INK, "linewidth": 1.8},
                    whiskerprops={"color": vs.AXIS}, capprops={"color": vs.AXIS},
                    flierprops={"markeredgecolor": vs.MUTED, "markersize": 5})
    for patch, color in zip(bp["boxes"], [vs.SERIES[0], vs.SERIES[1]]):
        patch.set_facecolor(color)
        patch.set_alpha(0.28)
        patch.set_edgecolor(color)
    ax.set_title("Spread: boxplot by measurement scale")
    vs.subtitle(ax, "Both admit mean & SD; only the ratio variable supports ratio comparisons")
    ax.set_ylabel("value")

    fig.tight_layout()
    fig.savefig(FIGURES / "fig02_ratio_distribution.png")
    plt.close(fig)


def main() -> None:
    vs.apply_style()
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGURES.mkdir(parents=True, exist_ok=True)
    df = load()

    nominal = describe_nominal(df)
    ordinal = describe_ordinal(df)
    interval_ratio = describe_interval_ratio(df)

    nominal.to_csv(TABLES / "desc_nominal.csv", index=False)
    ordinal.to_csv(TABLES / "desc_ordinal.csv", index=False)
    interval_ratio.to_csv(TABLES / "desc_interval_ratio.csv", index=False)

    plot_categorical(df)
    plot_ratio(df)

    print("== NOMINAL (city) ==")
    print(nominal.to_string(index=False))
    print("\n== ORDINAL ==")
    print(ordinal.to_string(index=False))
    print("\n== INTERVAL & RATIO ==")
    print(interval_ratio.to_string(index=False))

    # demonstration of why a mean on ordinal data misleads
    codes = df["purchase_frequency"].cat.codes
    print(
        "\nScale note: mean of the frequency codes = "
        f"{codes.mean():.2f} (between '{FREQ_ORDER[int(codes.mean())]}' and "
        f"'{FREQ_ORDER[int(codes.mean()) + 1]}') -> this number has NO "
        "substantive meaning, because the distances between categories are not "
        "guaranteed to be equal."
    )


if __name__ == "__main__":
    main()

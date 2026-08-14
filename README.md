# Sensory & Consumer Analytics — RTD Cold Brew Coffee

An applied statistics case study in FMCG market research: mapping the sensory
positioning of six *ready-to-drink* (RTD) cold brew coffees, and reducing three
Likert brand-liking items into a single index usable for reporting.

PCA on a descriptive sensory panel (6 products × 8 attributes) produces a product
positioning biplot, while a separate dimensionality-reduction workflow on the
consumer survey shows adequacy testing (Bartlett, KMO, parallel analysis) done
*before* the PCA, not after. Fully reproducible from synthetic data.

**All data in this repository is synthetic and every brand name is fictional.**
See [Data & ethics](#data--ethics).

---

![PCA biplot of the sensory positioning of six RTD cold brew coffees](outputs/figures/fig05_sensory_biplot.png)

## Key findings

| # | Finding | Implication |
|---|---|---|
| 1 | Two principal components explain **84.5%** of the sensory variation between products: PC1 (52.7%) = *smooth & aromatic ↔ astringent-bitter-acidic*; PC2 (31.8%) = *bitter, coffee-forward ↔ sweet, long aftertaste* | The competitive map of the category is adequately described by two axes; positioning does not require all 8 attributes |
| 2 | Prototype **V5X1** (Vanilla Oat) leads decisively on *Overall Aftertaste* (8.6/10) and *Sweetness* (6.6), but ranks lowest on *Smoothness* (4.3) and *Coffee Taste* (4.2) | Aftertaste is already a point of differentiation; body and smoothness are the formulation priorities |
| 3 | **K7B2** (Single Origin Gayo) occupies the same space as the strongest benchmark **NDB** — aroma 8.0 and coffee taste 8.3 with the lowest astringency (2.2) | Cannibalisation / head-to-head risk; needs non-sensory differentiation or repositioning |
| 4 | The three Likert brand-liking items are **unidimensional** (Bartlett p < 0.001; KMO 0.623; α = 0.743; PC1 = 66.6%) | Defensible to combine into one composite index rather than report three separate numbers |
| 5 | The PC1 score correlates **0.999** with the simple arithmetic mean of the three items | For 3 items the plain mean is sufficient — here PCA earns its place as a **diagnostic tool**, not a compression tool |

Finding 5 is the most important methodological point: dimensionality reduction is
not automatically useful merely because it can be run.

---

## Repository contents

```
├── data/
│   ├── raw/consumer_survey.csv           30 respondents × 9 variables (nominal→ratio)
│   ├── raw/sensory_panel_ratings.csv     12 panellists × 6 products × 8 attributes (long)
│   └── processed/                        mean matrix + composite scores
├── src/
│   ├── 00_generate_data.py               synthetic data generator (seeded)
│   ├── 01_descriptive_stats.py           Part 1 — descriptives per measurement scale
│   ├── 02_pca_likert.py                  Part 3 — adequacy + PCA + validation
│   ├── 03_biplot_sensory.py              Part 5 — PCA + sensory biplot
│   └── vizstyle.py                       single source of style for every figure
├── notebooks/01_analysis.ipynb           narrative version, meant to be read in order
├── outputs/figures/                      6 ready-to-use figures (PNG, 200 dpi)
├── outputs/tables/                       11 result tables (CSV, auditable numbers)
└── docs/
    ├── 00_case_brief.md                  problem statement for the case study
    ├── 01_conceptual_answers.md          measurement scales, model families, multivariate methods
    ├── 02_dimensionality_reduction.md    reduction methods + application
    ├── 03_biplot_interpretation.md       biplot interpretation + business recommendations
    └── data_dictionary.md                definition and scale of every variable
```

## How to run

```bash
pip install -r requirements.txt
```

```bash
python src/00_generate_data.py && python src/01_descriptive_stats.py && python src/02_pca_likert.py && python src/03_biplot_sensory.py
```

Every number and figure in this repository regenerates identically from the same
seeds (`SEED = 20240517`, `PANEL_SEED = 20`).

## Figures

| Figure | Content |
|---|---|
| `fig01_nominal_ordinal.png` | Descriptive statistics that are valid for nominal vs ordinal scales |
| `fig02_ratio_distribution.png` | Mean vs median on a skewed distribution; interval vs ratio boxplots |
| `fig03_likert_correlation.png` | Correlation matrix of the three Likert items |
| `fig04_likert_scree.png` | Scree plot + Kaiser criterion + parallel analysis threshold |
| `fig05_sensory_biplot.png` | **Positioning biplot, 6 products × 8 sensory attributes** |
| `fig06_sensory_heatmap.png` | The raw numbers behind the biplot |

## Method

- **PCA on the correlation matrix** (columns standardised) rather than covariance —
  so that attributes with a wide intensity range do not dominate a component
  simply because of their scale.
- **Adequacy testing before reduction**: Bartlett's test of sphericity, KMO/MSA
  per item, and the n : p ratio. All three are implemented by hand in
  `src/02_pca_likert.py` so the arithmetic can be audited.
- **Component retention** uses three criteria together: Kaiser, the scree plot,
  and Horn's parallel analysis (1,000 iterations) — not Kaiser alone, which is
  known to over-retain.
- **Ordinal robustness**: because the Likert items are ordinal, Pearson
  correlations are reported alongside Spearman as a cross-check.
- **Validation of the result**: Cronbach's α for index reliability, and a
  comparison of the PC1 score against the simple mean to test whether the PCA
  genuinely adds anything.

Stack: Python 3.11+, numpy, pandas, scipy, matplotlib. No heavy dependencies —
the statistical procedures are written out explicitly rather than called from a
black box.

## Data & ethics

- Every dataset in this repository is **synthetically generated** by
  `src/00_generate_data.py` from fixed seeds.
- **Brand names, product codes, panellists and respondents are entirely
  fictional.** Any resemblance to real products or companies is unintended.
- No client data, internal company data, or PII is used anywhere.
- The structure of this case study is a self-authored applied-statistics
  exercise; the numbers, product categories and all identities within it do not
  originate from anyone else's material.

## Licence

MIT — see [LICENSE](LICENSE).

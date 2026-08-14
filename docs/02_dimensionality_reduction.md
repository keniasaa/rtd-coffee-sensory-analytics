# Part 3 — Dimensionality Reduction

Script: [`src/02_pca_likert.py`](../src/02_pca_likert.py) ·
Tables: `outputs/tables/pca_*.csv` · Figures: `fig03`, `fig04`

---

## Section A — A map of dimensionality-reduction methods

Dimensionality reduction divides fundamentally in two: **selecting** a subset of
the original variables (*feature selection*), or **constructing** new variables
from combinations of the original ones (*feature extraction*). The second is
what is usually meant.

### Linear

| Method | Criterion optimised | Suited to | Limits |
|---|---|---|---|
| **PCA** | maximum explained variance | correlated numeric variables; exploration & positioning | assumes linear relationships; components do not always have a substantive reading |
| **Factor analysis (EFA)** | explaining covariance via latent factors | scale / questionnaire development | requires rotation and factor-count decisions |
| **LDA** | separability between classes | when class labels exist and should be discriminated | requires a categorical dependent variable |
| **MCA / Correspondence analysis** | inertia in a contingency table | **categorical / frequency data** | not for interval data |
| **Categorical PCA / polychoric PCA** | variance on the polychoric correlation | **Likert / ordinal items** | requires a latent-normality assumption |
| **PLS regression** | covariance of X with Y | many, mutually correlated predictors | requires a dependent variable |

### Non-linear / manifold

| Method | Use | Limits |
|---|---|---|
| **t-SNE** | visualising local clusters | distances between clusters are not interpretable; not reproducible without a seed |
| **UMAP** | visualisation, preserves global structure better | sensitive hyperparameters |
| **Autoencoder** | large, complex data (images, text) | needs a lot of data; not interpretable |
| **MDS (metric & non-metric)** | mapping from a distance / similarity matrix | requires an appropriate distance measure |

### For categorical & ordinal data

MCA (categorical), categorical/polychoric PCA (ordinal), and non-metric MDS
(rankings). This is where the wrong method is most often chosen: **classical PCA
assumes an interval scale.**

---

## Section B — Application: PCA on three brand-liking items

### Data

30 respondents × 3 Likert 1–5 items (`data/raw/consumer_survey.csv`):
`taste_liking`, `aroma_liking`, `repurchase_intent`.

### Why PCA was chosen

1. **All three items measure closely related constructs** (acceptance of the
   brand), so their correlations are expected to be high and same-signed —
   exactly the condition PCA requires. Observed correlations: 0.35–0.57
   (Pearson).
2. **The goal is to summarise, not to predict.** There is no dependent
   variable, so LDA and PLS do not apply.
3. **Few variables, all numeric and ordered**, so non-linear methods
   (t-SNE/UMAP) would be excessive and would destroy the interpretability of the
   coefficients.
4. **The result must be explainable to a client** as one index with visible
   weights — PCA provides that; an autoencoder does not.

A note of methodological honesty: single Likert items are **ordinal**, whereas
classical PCA assumes interval data. Accordingly:

- Pearson correlations are **accompanied by Spearman** as a cross-check — the
  results are nearly identical (0.52–0.58 vs 0.35–0.57), so the conclusion does
  not change;
- for a study with more items, **polychoric PCA / categorical PCA** would be the
  more appropriate choice and is recommended as a follow-up step.

### Step 1 — Adequacy testing *before* the PCA

This is the step most often skipped. Running PCA on data whose variables are
uncorrelated still produces components — components that mean nothing.

| Check | Value | Threshold | Result |
|---|---|---|---|
| n : p ratio | 30 : 3 (10 : 1) | ≥ 5 : 1 | ✅ |
| Bartlett's test of sphericity | χ² = 21.31 (df = 3), p = 9.1 × 10⁻⁵ | p < 0.05 | ✅ |
| KMO overall | 0.623 | ≥ 0.60 | ✅ (*mediocre* band) |
| MSA `taste_liking` | 0.659 | ≥ 0.50 | ✅ |
| MSA `aroma_liking` | 0.583 | ≥ 0.50 | ✅ |
| MSA `repurchase_intent` | 0.653 | ≥ 0.50 | ✅ |
| Cronbach's α | 0.743 | ≥ 0.70 | ✅ |

**Bartlett** rejects the hypothesis that the correlation matrix equals the
identity matrix: there is shared structure to reduce. **KMO 0.623** clears the
threshold but falls in the *mediocre* band — reported as it is, not rounded up.
A middling value like this is unsurprising for an instrument with only three
items, because KMO penalises small variable counts.

The KMO, Bartlett and α formulas are implemented by hand in the script (from the
partial correlation matrix) so that every number can be traced, rather than
emerging from a black-box function.

### Step 2 — PCA on the correlation matrix

The columns are standardised first, so the PCA runs on the **correlation**
matrix rather than covariance. For three items on the same scale the difference
is small, but the consistency matters: as soon as variables carry different
units, PCA on covariance becomes dominated by whichever variable has the widest
range.

| Component | Eigenvalue | Explained variance | Cumulative | Parallel analysis threshold |
|---|---|---|---|---|
| **PC1** | **1.997** | **66.6%** | 66.6% | 1.549 |
| PC2 | 0.653 | 21.8% | 88.3% | 1.101 |
| PC3 | 0.350 | 11.7% | 100.0% | 0.898 |

### Step 3 — How many components to retain?

Three criteria are used together, not one:

- **Kaiser (eigenvalue > 1):** only PC1 passes.
- **Scree plot:** a sharp elbow after PC1.
- **Horn's parallel analysis (1,000 iterations):** the PC1 eigenvalue (1.997)
  exceeds the random threshold of 1.549; PC2 (0.653) falls well below its own
  threshold (1.101).

All three agree: **one component.** Parallel analysis is included because the
Kaiser criterion alone is known to over-retain on small samples — here it
happens to give the same answer, but the agreement itself is the evidence.

📊 `fig03_likert_correlation.png`, `fig04_likert_scree.png`

### Step 4 — Loadings and their reading

| Item | PC1 loading | Communality |
|---|---|---|
| `aroma_liking` | 0.888 | 0.79 |
| `repurchase_intent` | 0.780 | 0.93 |
| `taste_liking` | 0.775 | 0.93 |

All loadings are positive and large (> 0.7): PC1 is a **general brand-liking
factor**. No item points in the opposite direction, so nothing needs
reverse-scoring or removal.

### Step 5 — Validation: is the PCA actually useful?

The PC1 score is rescaled to a 0–100 index (`brand_liking_index_100` in
`data/processed/consumer_survey_with_scores.csv`) so it can be used in
reporting. It is then compared against the simple mean of the three items:

> **correlation between the PC1 score and the mean of the 3 items = 0.999**

**This is the important finding, and it counts against the method itself.** For
three items with nearly equal loadings, PCA produces weights that are
practically uniform — so a plain mean ranks respondents identically. If the goal
is merely one reporting index, **the simple mean is the better choice**: easier
to explain to a client, stable across survey waves (PCA weights shift each wave
because they are estimated from the data), and requiring no weight
documentation.

The value of PCA in this case lies in its **diagnostic function**, not its
compression: PCA + Bartlett + KMO + α is what proves the three items really are
unidimensional, which is what makes combining them into a single index
defensible.

### When dimensionality reduction genuinely pays off

The compression value of PCA appears when (a) there are many variables — dozens
of sensory attributes or brand-image items, (b) the loadings are clearly
non-uniform so the weights carry information, or (c) the result will feed a
downstream model that multicollinearity would disturb. Cases (a) and (b) are
exactly what occurs in the sensory analysis in
[`03_biplot_interpretation.md`](03_biplot_interpretation.md) — there, 8
attributes are summarised into 2 axes at a cost of only 15.5% of the
information.

### Limitations

- n = 30 satisfies the 10 : 1 ratio for three items, but is small for stable
  correlation estimation; confidence intervals for correlations at this n are
  wide.
- Single Likert items are ordinal (see the note above).
- The synthetic data is generated from a single latent factor, so the
  one-dimensional structure recovered here is partly a consequence of the
  generator's design. What is demonstrated is the **procedure**, and that
  procedure applies identically to real data.

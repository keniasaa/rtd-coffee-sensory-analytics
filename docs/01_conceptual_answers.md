# Methodological Foundations

Four conceptual questions from the [case brief](00_case_brief.md), answered with
direct reference to the numbers produced by `src/`.

---

## Part 1 — Descriptive statistics per measurement scale

The principle is a single one: **the measurement scale determines which
mathematical operations carry meaning.** A statistic used outside those limits
will still return a number — that number simply means nothing.

| | Nominal | Ordinal | Interval | Ratio |
|---|---|---|---|---|
| **Nature of the data** | categories without order | ordered categories, unequal distances between them | equal distances, arbitrary zero | equal distances, absolute zero |
| **Central tendency** | mode | median, mode | mean, median, mode | mean (arithmetic & geometric), median, mode |
| **Dispersion** | frequency, proportion, index of qualitative variation | range, quartiles, IQR, percentiles | SD, variance, range | SD, variance, range, **coefficient of variation** |
| **Distribution shape** | — | — | skewness, kurtosis | skewness, kurtosis |
| **Visualisation** | bar chart, pie chart (only with few categories) | ordered bar chart, diverging stacked bar | histogram, boxplot | histogram, boxplot, Lorenz curve |
| **Example in this case study** | `city` | `age_group`, `purchase_frequency`, Likert items | `preferred_serving_temp_c` | `bottles_per_week`, `monthly_spend_idr` |

**Why the mode for nominal data.** Unordered categories cannot be summed or
ranked, so the only meaningful "centre" is the most frequent category. From
`outputs/tables/desc_nominal.csv`: Jakarta, 10 respondents (33.3%) — that is the
mode. A median "city" is undefined.

**Why the median for ordinal data, not the mean.** Ordinal data has order, but
the distance between categories is not guaranteed to be equal: the step
*Rarely → Monthly* is not necessarily the same size as *Weekly → Daily*.
`src/01_descriptive_stats.py` prints the demonstration — the mean of the
purchase-frequency codes comes out at **1.67**, which sits "between Monthly and
Weekly". That number has no substantive referent; the median (**Weekly**) does.

A note on practice: in market research, Likert scores that are **summated** (an
index built from several items) are generally treated as interval and may be
averaged — a widely used convention that this case study also follows (see
[`02_dimensionality_reduction.md`](02_dimensionality_reduction.md)). But a
**single Likert item** remains ordinal. That distinction is the one most often
skipped.

**Why interval data admits mean & SD but not ratios.** A preferred serving
temperature of 6.5 °C vs 13 °C — the 6.5-degree difference is meaningful, but
"twice as cold" is not, because 0 °C is not an absolute zero. This is why the
**coefficient of variation (CV) is not reported for the interval variable** in
`outputs/tables/desc_interval_ratio.csv` — that cell is deliberately left empty.

**Why ratio data gains the CV.** Zero means "none", so ratios and the CV are
meaningful. Monthly spend has a CV of 54.8% while bottles per week has 63.3% —
the relative variability of the two can be compared directly even though their
units differ. That comparison is only valid on a ratio scale.

**One note on mean vs median.** Monthly spend is right-skewed (skewness 0.78):
the mean of IDR 152,933 sits above the median of IDR 149,500. For reporting
market size, the median better represents the typical consumer; the mean is
still required when the quantity of interest is total market value. The choice
follows from the business question, not from preference.

📊 `fig01_nominal_ordinal.png`, `fig02_ratio_distribution.png`

---

## Part 2 — Differences between model families

All five are often lumped together as "effect analysis", when in fact they
differ on three points: the form of the dependent variable, the form of the
assumed relationship, and whether the model may contain more than one equation.

| | Dependent variable | Form of relationship | Number of equations | Latent variables | Primary output |
|---|---|---|---|---|---|
| **Linear regression** | continuous | linear & additive | one | no | β coefficients, R² |
| **Logistic regression** | categorical (binary/multinomial) | linear on the logit scale | one | no | odds ratios, probabilities |
| **Decision tree regression** | continuous | non-parametric, hierarchical (recursive partitioning) | one | no | split rules, per-leaf predictions |
| **Path analysis** | continuous (possibly several) | linear, may be chained | many, simultaneous | no | direct, indirect and total effects |
| **SEM** | continuous / latent | linear, chained | many, simultaneous + measurement model | **yes** | structural coefficients + loadings + fit indices |

**Linear regression** models the mean of the dependent variable as a linear
function of the predictors. Appropriate when the target is numeric and the
relationship can be assumed linear. Example: predicting *repurchase intent* from
sweetness and smoothness intensity.

**Logistic regression** is used when the target is categorical. What is modelled
is not the value itself but the log-odds of the event, so predictions always
fall within 0–1. Example: the probability that a respondent chooses a prototype
over a benchmark. Note that forcing linear regression onto a binary target
produces predictions outside [0,1] and non-constant residual variance.

**Decision tree regression** assumes no functional form at all. The data is
repeatedly partitioned on the predictor value that most reduces error, and each
leaf then predicts the mean within it. Strengths: interactions and non-linear
relationships are captured automatically, and the result reads naturally as a
set of rules. Weaknesses: a single tree is unstable (a small change in the data
can alter its structure) and it yields no coefficients whose significance can be
tested. Example: finding the combination of sensory attributes that separates
high-acceptance from low-acceptance products.

**Path analysis** is a system of several regressions estimated jointly, so that
a causal chain can be decomposed into **direct** and **indirect** (mediated)
effects. All of its variables are directly measured. Example: aroma → perceived
quality → purchase intent; path analysis separates out how much of the aroma
effect flows through perceived quality.

**SEM** adds a further layer on top of path analysis: the **measurement model**.
Constructs that cannot be measured directly (brand trust, perceived quality) are
represented by latent variables estimated from several questionnaire indicators
at once, so that measurement error is modelled rather than ignored. This is why
SEM requires larger samples and produces model fit tests (CFI, TLI, RMSEA).
Example: testing a brand equity model with awareness, perceived quality and
loyalty constructs, each measured by 3–5 items.

In short: **regression answers "how large is the effect"; path analysis answers
"through which route"; SEM answers "through which route, for constructs that
cannot be measured directly".**

---

## Part 4 — Multivariate analyses

Multivariate analysis handles more than two variables at once. What separates
one technique from another is **whether a dependent variable exists**:
*dependence* techniques test effects, *interdependence* techniques look for
structure.

### 1. Multiple linear regression — *dependence*

One continuous dependent variable, several predictors. Gives a measure of each
predictor's contribution while controlling for the others.
**Example:** modelling *overall liking* from the eight sensory attributes to
learn which attribute most drives acceptance — the core of *preference drivers
analysis*. What must be checked: multicollinearity (VIF). In our data,
astringency and smoothness correlate at −0.95, so the two cannot both enter the
model untreated.

### 2. MANOVA — *dependence*

Tests the effect of one or more categorical factors on **several** continuous
dependent variables simultaneously. Unlike running many separate ANOVAs, MANOVA
accounts for the correlation between the dependent variables and controls the
overall type I error rate.
**Example:** testing whether the six products differ significantly across all
eight sensory attributes at once. Ideally this step precedes the biplot: PCA
maps the differences, MANOVA tests whether they are real.

### 3. Cluster analysis — *interdependence*

Groups similar objects without any pre-existing labels. Requires three decisions
that must be reported: the distance measure, the linkage method, and the number
of clusters.
**Example:** segmenting consumers from consumption patterns and taste
preferences in order to target a new line. For our sensory data, hierarchical
clustering on a Euclidean distance matrix would place NDB, K7B2 and M3D9 in a
single "smooth-aromatic" family — consistent with the biplot.

### 4. PCA / Factor analysis — *interdependence*

Summarises many correlated variables into few dimensions. PCA is oriented toward
maximising explained variance; factor analysis is oriented toward explaining
covariance through latent factors. **Example:** used in this case study — see
[`02_dimensionality_reduction.md`](02_dimensionality_reduction.md).

### 5. Conjoint analysis — *dependence*

Decomposes preference for product profiles into utility values per attribute
level, then simulates market share.
**Example:** measuring the trade-off between price, pack size and sweetness
level before settling on the final SKU.

### 6. Correspondence analysis — *interdependence*

The counterpart of PCA for **categorical frequency data**: it maps the rows and
columns of a contingency table into the same space.
**Example:** mapping brand × image associations ("modern", "affordable",
"premium") from brand-image checklist data — a very common case in market
research, and the right choice precisely when PCA does not apply because the
data is not interval.

---

## Part 6 — Tooling

> Fill in the level column according to your own assessment before publishing.

| Tool | Level | Used for |
|---|---|---|
| Excel | Advanced | Fast processing, pivots, QC of field data |
| SQL | Intermediate | Extraction & aggregation from the warehouse |
| SPSS | Intermediate | Hypothesis testing, ANOVA/MANOVA, reliability |
| SEM-PLS (SmartPLS) | Intermediate | Structural models with latent variables |
| Looker Studio | Advanced | Periodic reporting dashboards |
| Tableau | Intermediate | Visual exploration & presentation of findings |
| Python | Beginner–Intermediate | Reproducible analysis — this entire repository |
| R | Beginner | Statistical tests & sensory research packages |

The level convention used here: **Beginner** = able to follow an existing
procedure; **Intermediate** = able to choose a method and carry out the analysis
independently; **Advanced** = able to design a workflow from scratch and audit
someone else's results.

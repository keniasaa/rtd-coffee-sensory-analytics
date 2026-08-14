# Part 5 — Biplot Interpretation

Script: [`src/03_biplot_sensory.py`](../src/03_biplot_sensory.py) ·
Figure: `outputs/figures/fig05_sensory_biplot.png` ·
Tables: `outputs/tables/sensory_*.csv`

![PCA biplot of sensory positioning](../outputs/figures/fig05_sensory_biplot.png)

---

## How to read this biplot

Four reading rules, and only four:

1. **Arrow direction** = the direction in which that attribute's intensity
   increases.
2. **Angle between arrows** ≈ the correlation between attributes. Close
   together → positively correlated; ±90° → essentially unrelated; opposed at
   180° → negatively correlated.
3. **Arrow length** = how well that attribute is represented by the two
   components drawn. A short arrow means most of its variation lives in another
   component, so its position **must not** be read as confidently as a long
   arrow's.
4. **Product position** is read by projecting it onto the arrow direction, not
   by its distance to the arrowhead. A product far along an arrow's direction =
   high intensity on that attribute.

What must **not** be done: reading the PC1/PC2 axes as "good" and "bad". The
axes are merely the directions of greatest variation; which direction is
desirable is determined by consumer preference data, not by PCA.

---

## Component structure

| Component | Variance | Cumulative |
|---|---|---|
| PC1 | 52.7% | 52.7% |
| PC2 | 31.8% | **84.5%** |
| PC3 | 9.4% | 93.9% |

Two components absorb 84.5% of the between-product variation — high enough to
use a two-dimensional biplot as the category map. The remaining 15.5% is not
lost, merely not drawn; PC3 (9.4%) belongs largely to *Acidity* (see the note
below).

### Attribute loadings

| Attribute | PC1 | PC2 | Arrow length | Representation (2 PC) |
|---|---|---|---|---|
| Smoothness | **−0.918** | 0.387 | 1.00 | 99% |
| Coffee Taste | −0.699 | **−0.651** | 0.96 | 91% |
| Astringency | **0.850** | −0.413 | 0.95 | 89% |
| Sweetness | 0.290 | **0.888** | 0.93 | 87% |
| Coffee Aroma | **−0.873** | −0.311 | 0.93 | 86% |
| Bitterness | 0.585 | **−0.716** | 0.92 | 85% |
| Overall Aftertaste | 0.661 | 0.554 | 0.86 | 74% |
| Acidity | 0.733 | −0.308 | **0.79** | **63%** |

**PC1 (52.7%) — the extraction-smoothness axis.**
Negative pole: Smoothness (−0.92) and Coffee Aroma (−0.87). Positive pole:
Astringency (0.85) and Acidity (0.73). This axis separates smooth, aromatic
products from astringent, sharp ones — a pattern consistent with coffee
extraction theory: over-extraction raises astringency and bitterness while
dulling aroma.

**PC2 (31.8%) — the sweet vs coffee-forward axis.**
Positive pole: Sweetness (0.89) and Overall Aftertaste (0.55). Negative pole:
Bitterness (−0.72) and Coffee Taste (−0.65). This axis separates sweet products
with a long finish from those with a dense coffee character.

### Attribute relationships read from the arrow angles

Every claim below was confirmed against the actual correlation matrix (printed
by the script), not merely eyeballed from the picture:

| Pair | Angle in the biplot | Actual correlation |
|---|---|---|
| Astringency ↔ Bitterness | close together | **+0.78** |
| Astringency ↔ Smoothness | opposed | **−0.95** |
| Coffee Aroma ↔ Coffee Taste | close together | **+0.79** |
| Sweetness ↔ Coffee Taste | opposed | **−0.76** |
| Sweetness ↔ Overall Aftertaste | acute angle | **+0.62** |
| Sweetness ↔ Astringency | ±90° | **−0.09** |

The last pair is an example of correctly reading a right angle: sweetness and
astringency in this category **vary independently** — a product can be both
sweet and astringent (and V5X1 indeed is).

---

## Position of each product

| Product | PC1 | PC2 | Dominant character |
|---|---|---|---|
| **KRT** Kopi Rakata Original | 0.85 | −1.03 | Most bitter (8.0) & astringent (6.5); lowest smoothness (3.2) |
| **NDB** Nordbrew Cold Brew | −1.04 | 0.27 | Smooth (7.6), second-lowest astringency (2.7) |
| **SGK** Sanggar Kopi Susu | −0.03 | −0.54 | Neutral on nearly every attribute — a "safe" profile |
| **V5X1** Vanilla Oat Cold Brew | 1.28 | 0.89 | Highest aftertaste (8.6) & sweetest (6.6); lowest coffee taste (4.2) |
| **M3D9** Arabica Sweet Blend | −0.21 | 0.56 | Sweet (6.2) and smooth (6.8) at once |
| **K7B2** Single Origin Gayo | −0.85 | −0.14 | Highest aroma (8.0) & coffee taste (8.3); lowest astringency (2.2) |

**KRT** sits in the lower-right quadrant, aligned with the Bitterness and
Astringency arrows and opposed to Smoothness. This is a *dark roast* black
coffee profile: strong but rough. Its position is the most extreme in the
category — a clear differentiator, and simultaneously the most exposed to
consumers looking for an easy-drinking beverage.

**NDB** and **K7B2** occupy almost the same space on the left: smooth,
aromatic, low in astringency. The distance between them on the map is the
**smallest** of any product pair. For the client this is an actionable finding:
the K7B2 prototype is sensorially almost indistinguishable from the strongest
market benchmark.

**V5X1** stands alone in the upper right — the only product far along both the
Overall Aftertaste **and** Sweetness arrows. Its aftertaste of 8.6 is the
highest value in the entire matrix. But its position on the positive side of PC1
also means it shares space with Astringency: its smoothness is only 4.3, the
second-lowest after KRT. So the profile reads: sweet, long-finishing, but not
yet smooth in *body*.

**M3D9** sits near the centre with a slight push toward Sweetness and
Smoothness — the most "middle-of-the-road" combination without being bland.

**SGK** lands almost exactly on the origin. The correct interpretation: this
product **has no standout sensory attribute**, not that it has no flavour. A
central position = close to the category average on every attribute.

---

## Recommendations

To be read as hypotheses for testing against consumer preference data, not as
final conclusions.

1. **V5X1 — fix the body, keep the aftertaste.** Aftertaste and sweetness are
   already its own space in the category. What needs work is smoothness (4.3)
   and coffee taste (4.2). Reformulation direction: raise smoothness without
   lowering aftertaste — and because these two attributes are nearly orthogonal
   in PC1–PC2, that is statistically feasible.
2. **K7B2 — reposition, or differentiate non-sensorially.** It goes head to head
   with NDB on a nearly identical profile. The options: shift the formulation
   (for instance raise acidity as a *single origin* claim, currently only 4.4)
   or compete on price, packaging and origin story.
3. **M3D9 — the safest *mainstream* candidate.** A central position with a
   sweet-smooth tendency is usually the profile with the broadest acceptance.
   Requires confirmation with a hedonic test.
4. **Empty space on the map.** The upper-left quadrant (smooth + sweet, low
   bitterness) is relatively vacant: no product genuinely occupies it. This is a
   *white space* candidate for the next formulation.
5. **Next analytical steps:** MANOVA to test whether the differences between
   products are significant, then *preference mapping* (the sensory PCA joined
   with consumer liking scores) to establish which direction on the map the
   market actually wants. The biplot answers "where these products differ", not
   "which one is better liked".

---

## Limitations that must be stated

- **Six products, eight attributes.** There are fewer rows than columns, so the
  matrix has a maximum rank of 5 and the correlations between attributes are
  estimated from only 6 points. A correlation figure like −0.95 between
  Astringency and Smoothness should be read as a strong indication, not a
  precise estimate. This is an inherent limitation of sensory analysis in
  categories with few products, not a calculation error.
- **Acidity is the most weakly represented** (shortest arrow, 63%
  representation; 34% of its variance sits in PC3). Its position on this
  two-dimensional map is the least dependable.
- **A biplot maps difference, not significance.** Two products can appear far
  apart on the map while their difference is not statistically significant.
  Formal tests (MANOVA / per-attribute ANOVA with a multiple-comparison
  correction) have not been run here.
- **No preference data.** This map is purely descriptive-sensory. Without liking
  scores there is no basis for claiming which position is better.
- **Synthetic data.** The two-dimensional structure that emerges is partly a
  consequence of the generator's design. What this portfolio demonstrates is the
  analytical procedure and how to read it.

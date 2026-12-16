# Feature Geometry and Silicon Etch Depth

**Equal nominal width failed to predict equal depth.** Tang et al. reported a trench deeper than 520 µm and a circular hole 413 µm deep at the same nominal 15 µm opening and 150 min ramped recipe. Hydraulic diameter improves one conditional prediction, but reverses the reported ordering of a short rectangle and a circular hole. Local pattern loading remains an alternative explanation.

[One-page conclusion](conclusion.pdf) · [Source observations](observations.csv) · [Python analysis](analysis.py) · [Predictions](results/predictions.csv)

![Reported and predicted depths for a trench, two holes and a short rectangle. Open arrows indicate lower limits.](results/depth.png)

## 1. Process comparability and selection criteria

The sole source is Y. Tang, A. Sandoughsaz and K. Najafi, [Ultra High Aspect-Ratio and Thick Deep Silicon Etching (UDRIE)](https://engineering.purdue.edu/oxidemems/conferences/mems2017/PDFs/Papers/pg0700.pdf), IEEE MEMS 2017, pp. 700–703. Page references follow the printed proceedings.

| Evidence | Treatment |
|---|---|
| p. 702, Deep HAR Circular Holes, and p. 703, Fig. 8 | Primary comparison. The text pairs a 15 µm trench with a 15 µm hole at 150 min. The trench length is unspecified and treated as long by context. The paper establishes a shared nominal process, without documenting a common wafer or surrounding fill. |
| p. 702, Fig. 4 | Conditional calibration only. The caption and paragraph say 150 min. The image says 180 min. The panel and nearby text specify 500 µm Si, whereas the general methods mention 550 µm for narrow features. |
| pp. 702–703, Figs. 6–7 | Twenty digitized long-trench points retained for audit only. A separate test on 1 mm Si ran for **>130 min**. The plotted point near 14 µm and 520 µm cannot be substituted for the 15 µm textual bound. |
| Figs. 2, 3 and 5 | Excluded. Fixed recipes in Figs. 2–3 and the explicit 180 min experiment in Fig. 5 lie outside the study condition. |

If the 180 min heading of Fig. 4 is correct, no matched numerical training curve remains. The direct same-width discrepancy survives that ambiguity. The paper also reports a deeper 8 × 50 µm rectangle than the 15 µm hole in the same discussion. Its time is inferred from context and its absolute depth is unspecified. No result is divided by time. Ramping changes the etch conditions over the run.

## 2. Model and scoring rules

The common response is ordinary least squares on six long trenches with nominal widths of 2, 3, 4, 5, 6 and 10 µm. A log response captures diminishing depth increments with one slope. The two predictors were specified before calibration. The held-out openings contribute no parameters.

- **Width** uses the short side or circular diameter.
- **Hydraulic diameter** uses half of 4A/P, where A and P are the opening area and perimeter. This gives D/2 for a circle and WL/(W + L) for a rectangle. The factor of two puts the long-slot limit on the width scale. With lengths above 1000 µm, the difference from width in the calibration set is less than 1%.

Both predictors therefore give the same trench fit, **depth in µm = 206.742 + 116.029 ln(x / 1 µm)**. Training RMSE is 4.09 µm. Long trenches alone cannot select between these predictors. The log law describes the observed range and imposes no physical wafer stop.

| Opening | Reported depth (µm) | Width (µm) | Hydraulic (µm) | Interpretation |
|---|---:|---:|---:|---|
| 15 µm trench | >520 | 521.0 | 521.0 | Both extrapolate and clear the lower bound. |
| 15 µm hole | 413 | 521.0 | 440.5 | Overpredictions of 108.0 and 27.5 µm. Only the hydraulic input lies inside calibration. |
| 25 µm hole | >500 | 580.2 | 499.8 | Both extrapolate. The width result exceeds the 550 µm wafer. The hydraulic estimate falls 0.2 µm below the threshold. |
| 8 × 50 µm rectangle | Deeper than the 15 µm hole | 448.0 | 430.8 | Both predictions exceed 413 µm but fall below their own predictions for that hole. |

The 25 µm projection above wafer thickness could imply breakthrough. It cannot be interpreted as 580 µm of measured penetration in this wafer. A lower bound permits no exact residual. The hydraulic estimate is within the label sensitivity of the threshold. The sole numerical hole comparison gives no reliable overall accuracy estimate. Linear interpolation between the 6 and 10 µm trenches also overpredicts the smaller hole at an effective width of 7.5 µm (436.25 µm).

**The ordering test is independent of the log fit.** The short rectangle has an effective hydraulic width of 400/58 = 6.90 µm, below 7.50 µm for the hole. Any strictly increasing function of that single predictor puts the rectangle shallower. The width rule also places 8 below 15. This failure concerns the nominal dimensions in the paper. Mask bias, section placement, local fill or a different run could change the ranking.

## 3. Extraction and uncertainty

[observations.csv](observations.csv) records nominal dimensions, wafer thickness, variant, duration, source, role and observation type. NR denotes unreported information and NA means inapplicable. The process values containing > are strict bounds. For depth, the relation column governs interpretation. The rectangle references H15 and has a blank numerical field. The blue 413 µm label in Fig. 8 refines the >400 µm statement in the image and text. Both describe the same observation.

- **Printed annotations.** No experimental error bars, replicate scatter or sectioning uncertainty are supplied for the selected measurements. A ±0.5 µm sensitivity assumes rounding of whole-micrometer labels. It is independent of metrology accuracy. The script propagates the worst possible combination of these shifts through the linear fit. The H15 predictions shift by at most 1.08 and 0.60 µm respectively, before allowing ±0.5 µm on the hole label itself. Bounds and orderings receive no invented error bars.
- **Figure 7.** Render PDF page 4 at 216 dpi, origin top left. Crop pixels (915, 140) to (1640, 1350). The CSV records approximate diamond centers relative to the crop. Linear ticks span x = 153.5–582.5 for 5–105 µm and y = 365–45 for 450–800 µm. Widths are inferred to the nearest micrometer. A five-pixel marker radius corresponds to about ±1.2 µm horizontally and ±6 µm vertically. The script verifies the coordinate conversion. The PDF SHA-256 is `2190b2aeaad7a9bec17207dd69e8660ba5821e354afdb93126f81d3913697d53`.

## 4. A mask experiment separating shape and loading

Use a single 150 min ramped run on 1 mm Si with a common mask stack. Place one centered test opening in each 2 × 2 mm cell. Cross four shapes with two exposed fractions for eight cells per block. Repeat complete randomized blocks at six wafer positions, balancing radial position and trench orientation. Treat blocks as within-wafer replicates. Additional wafers would be needed for run-to-run conclusions.

| Opening | Target area (µm²) | Purpose |
|---|---:|---|
| 15 µm circle | 176.7 | Reference |
| 15 × 50 µm slot | 750 | Fixed-width shape comparison |
| 15 × 1200 µm trench | 18,000 | Long limit at the same width |
| 8 × 50 µm slot | 400 | Direct check of the ordering failure |

1. **Shape at matched area.** Set total open area to 200,000 µm² (5%) per cell, including the central feature. Subtract the target area from that budget. Add symmetric dummy apertures on a common grid with a fixed central clearance. Repeat at 600,000 µm² (15%). Match exposed fractions within nested 0.5, 1 and 2 mm square windows by compensating each annulus separately. Verify the final layout by polygon intersection. Keep guard regions identical.
2. **Loading at matched shape.** Compare the 5% and 15% cells for each identical target. Keep the nearest dummy sites fixed, vary the remaining occupied sites symmetrically and record actual exposed area after lithography. This controls area at specified scales. Dummy placement and perimeter can still matter.
3. **Measurement and rejection.** Measure actual opening dimensions, then acquire centered cross sections with a common depth reference and blinded repeat readings. Establish repeatability well below the proposed 10 µm practical margin. Estimate paired differences across blocks. If 90% equivalence intervals for all equal-width shape contrasts fall inside ±10 µm at both fills, while loading contrasts clearly exceed that margin, reject a material shape effect under the tested conditions. Wide intervals are inconclusive. A reproducibly deeper 8 × 50 µm rectangle at fixed fill with measured hydraulic width still below the hole rejects the monotone hydraulic model specifically. Other shape mechanisms remain possible.

## Reproduction

Use Python 3.12 in a clean environment. After installing the dependencies the study runs offline.

```sh
python -m pip install -r requirements.txt
python analysis.py
python conclusion.py
```

The first script verifies extraction and training membership, prints fit diagnostics and writes the figure and prediction table. Signed errors are prediction minus observation. The second rebuilds the one-page PDF. The [MIT license](LICENSE) covers the original project materials. The paper remains under its original terms.

<!-- Summary of feature geometry and silicon etch depth. -->

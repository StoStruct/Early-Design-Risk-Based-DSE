# Data dictionary

[Repository home](../README.md) · [Analysis guide](../analysis/README.md) · [Sources](SOURCES.md)

## Start with a design

[Nominal membership](../analysis/results/nominal_membership.csv.gz) contains one row for each structural configuration and window-to-wall ratio (WWR). For each material, nine levels of four parameters yield 6,561 structural configurations. Two materials and five WWRs give 65,610 alternatives. Of these, 1,723 are efficient across all six measures.

```python
import pandas as pd

d = pd.read_csv("analysis/results/nominal_membership.csv.gz")
print(d.groupby("material").joint.sum())  # conc = 689, steel = 1034
feasible = d.loc[(d.wwr == 22) & (d.cost <= 9.0) & (d.EE <= 32.0)]
print(feasible.groupby("material").ellr.min().round(3))
```

### Coordinates and outputs

| Field | Definition | Units or values |
| --- | --- | --- |
| `material` | Frame type | `conc` for reinforced concrete, `steel` for steel |
| `sid` | Structural configuration identifier, shared by all WWRs within one grid | Zero-based, local to that grid |
| `k, y, p, pc` | Normalized improvement in stiffness, yield strength, pre-capping deformation capacity and post-capping deformation capacity, in that order | Each from 0 to 1 |
| `wwr` | Window-to-wall ratio | 22, 26.5, 31, 35.5, 40 percent |
| `ellr` | Expected lifetime loss ratio over 50 years | Percent of replacement cost |
| `p_mce` | Conditional probability of collapse at the maximum considered earthquake intensity and median collapse drift | Fraction from 0 to 1 |
| `cost, LCC` | Initial cost and 50-year life-cycle cost | Million US dollars |
| `EE, OE` | Embodied energy including expected seismic consequences, and operational energy over 50 years | TJ |
| `loss_C, loss_E, loss_LCC` | Pareto efficiency for ELLR paired with initial cost, embodied energy or life-cycle cost | Boolean |
| `risk_C` | Pareto efficiency for collapse probability and initial cost | Boolean |
| `joint` | Pareto efficiency across all six measures | Boolean |

All six measures are minimized. Dominance is assessed after rounding to ten decimal places. Equal objective vectors retain all tied designs. For a constrained comparison, filter the applicable design space before finding the minimum. A two-objective front may omit a configuration that is preferable once a third constraint is imposed.

## Acceleration records

The [record manifest](../analysis/structural/inputs/records/manifest.csv) lists 80 input files, each with 4,096 samples in cm/s² spaced at 0.01 s. The nominal Newmark integration uses four substeps per sample (0.0025 s) and 5% viscous damping. Each record has its own SHA-256 checksum. Preserve the original line endings when copying these files.

## Structural grids

[model.py](../analysis/model.py) defines the parameter order. The all-zero vector describes the baseline design. The initial stiffness ratio is `1 + 0.25*k`. Both axes of the original backbone are scaled by 0.46. The spring ordinates are calculated before varying initial stiffness while preserving both plastic deformation intervals. The original ordinates are listed in [Table A1](../tables/tableA1_backbones.csv).

| Grid | Configurations per frame | Use |
| --- | ---: | --- |
| F3 | 81 | All combinations of three levels, backbone uncertainty and resampling |
| F4 | 256 | All combinations of four levels, matched to R52 |
| F5 | 625 | All combinations of five levels, Monte Carlo assessment |
| F9 | 6,561 | All combinations of nine levels, nominal estimates |
| R17 | 81 | Restricted search matched to F3 |
| R52 | 256 | Restricted search matched to F4 |
| R129 | 641 | Densest restricted search |

For *n* levels the full factorial search contains *n*⁴ points per frame. The restricted search varies one parameter at a time or all four at the same level, yielding 1 + 5(*n* − 1) distinct points. Coarser nested searches are extracted from these grids. Identical points across searches are merged using material and normalized coordinates rounded to twelve decimals. The union has 7,641 configurations per frame.

For each grid in [analysis/data](../analysis/data/), the `.csv.gz` contains the results at 22% WWR. The matching `.npz` contains `sid`, `peak` and `zero`. Rows correspond to the CSV row order. The 80 columns of `peak` and `zero` follow record IDs 1 through 80. The diagnostic NPZ files contain the two response arrays in F3 order. These files store peak demands and event flags. Full time series of structural response are not saved.

```python
import numpy as np
import pandas as pd

g = pd.read_csv("analysis/data/F9.csv.gz")
with np.load("analysis/data/F9.npz", allow_pickle=False) as r:
    np.testing.assert_array_equal(g.sid.to_numpy(), r["sid"])
    print(r["peak"].shape)  # (13122, 80)
    print(np.median(r["peak"][0]))  # median across the baseline RC responses
```

### Configuration-level fields

| Fields | Interpretation |
| --- | --- |
| `period`, `dy, dc, du`, `fy, fc` | Fundamental period in seconds, yield/capping/zero-resistance drift ratios and yield/capping base shear-to-weight ratios. |
| `med_peak`, `lost`, `events` | Median peak roof drift ratio, count of analyses with lateral resistance lost and total count classified as collapse at the median drift threshold. |
| `linear_a, linear_b, sigma` | Intercept, slope and residual dispersion of the log–log seismic demand regression. |
| `mce_g, dbe, p_drift` | MCE intensity in g, predicted median roof drift ratio at the design basis earthquake intensity, and conditional probability of exceeding a 2% roof drift ratio there. |
| `repair_s, repair_ns, replace` | Structural repair, drift-sensitive nonstructural repair and collapse contributions in percentage points of ELLR. Their sum is `ellr`. |
| `env`, `E0` | Envelope coordinate with `wwr = 40 - 18*env` and embodied energy before earthquake damage in TJ. |
| `dk_cost, dk_E0` | Contributions of stiffening already included in `cost` and `E0`. |
| `common_ellr, common_mce` | Diagnostic values at the baseline period of a frame. Use `ellr` and `p_mce` for the study results. |

## Collapse and loss

The median roof drift limits coded in [pbee.py](../analysis/structural/rsb/pbee.py) are **5.55% for RC** (1.5 × 0.0370) and **7.065% for steel** (1.5 × 0.0471). The manuscript draft lists 5.66% and approximately 7.1%. The archived calculations use the coded values, also recorded in the [calibration pairs](../analysis/structural/results/drift_pairs.csv). A change in the RC input would require recomputing the affected assessments and updating the reference checks.

For a given drift threshold, collapse is indicated by reaching the threshold or losing lateral resistance on the descending branch. A zero restoring force during unloading does not trigger the flag. This is a modeling proxy for collapse. A single-degree-of-freedom response cannot establish gravity-load instability directly. The fragility calculation uses the median threshold for `p_mce`. ELLR integrates over a lognormal threshold with logarithmic standard deviation 0.10 and over the seismic hazard. The collapse consequence is 110% of replacement cost.

Some historical fields use `replacement` or `replace` to describe the economic consequence of the modeled collapse event. WWR changes the cost and energy estimates. The same structural response and drift-sensitive component inventory are used at all five WWRs.

## Reading percentages

An ELLR of 0.679 in the CSV means 0.679% of replacement cost. An entry of 0.145 in `p_mce` means a probability of 14.5%. A change from 1.098% to 0.929% is a reduction of 0.169 percentage points, or about 15.4% relative to the initial ELLR.

In Table 5, `overall_min_lost_pct` is the fraction of trials, expressed in percent, in which the reference minimum was lost through screening. The reversal columns compare the lateral system selected before or after reassessment with the reference selection. Changes in system and loss of a specific design are different outcomes. The final two columns give the mean increase in ELLR across all trials in percentage points and relative percent.

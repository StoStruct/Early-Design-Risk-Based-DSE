# Sources and reuse

[Repository home](../README.md) · [Analysis guide](../analysis/README.md) · [Data dictionary](DATA.md)

## Case study

**Mohsen Zaker Esteghamati.** *Risk-informed exploration of trade-offs among seismic performance, cost and energy use in early building design.* Department of Civil and Environmental Engineering, Utah State University. Identify the revision of this repository alongside the manuscript when citing the results.

The numerical work in this repository begins with the supplied Charleston inventory, structural properties, acceleration histories and economic and energy estimates. It includes the Python implementation of the nonlinear oscillator, demand and loss estimation, Pareto comparisons, sensitivity analyses, limited-data trials and manuscript plots. Earlier site eligibility decisions and the original generation of the synthetic records and building cost and energy estimates precede this study.

## Input provenance

| Source | Material used here |
| --- | --- |
| M. M. Flint, M. Zaker Esteghamati and Y. Shahtaheri (2019). [VT-RSB scripts and data](https://github.com/flintm/rsb-illustration/tree/59d0810756f67338e37e513ad127e77362fedb70), revision `59d0810756f67338e37e513ad127e77362fedb70`. | [Inventory and site hazard](../analysis/structural/inputs/m1/), [hazardInfo.mat](../analysis/structural/inputs/hazardInfo.mat), [RC](../analysis/structural/inputs/EDP_conc.mat) and [steel](../analysis/structural/inputs/EDP_steel.mat) calibration demands, pushover anchors and case assumptions. The original spectral ordinates are preserved in the `archived_g` column of [sa.csv](../analysis/structural/inputs/sa.csv). |
| M. Flint, M. Eatherton and H. Tahir (2019). [Seismic, Hurricane, and Tsunami Vulnerability Database and Pinch-Point Taxonomy for Mid-rise Commercial Buildings](https://doi.org/10.17603/ds2-09nn-ze82), DesignSafe-CI, v1. | Source inventory for the preliminary comparison. This repository contains the 11-building case input distributed with VT-RSB. |
| M. Zaker Esteghamati and M. M. Flint (2021). [Developing data-driven surrogate models for holistic performance-based assessment of mid-rise RC frame buildings at early design](https://doi.org/10.1016/j.engstruct.2021.112971), *Engineering Structures*, 245, 112971. | [240 first-mode periods](../analysis/data/period_sample.csv) from the author's project files. The first row of Period.mat was grouped by geometry, using four-story buildings identified from Xsamples.mat and H.mat. Only the extracted periods are required for the stiffness-range check. |
| Original Charleston project files supplied by the author | [80 synthetic acceleration histories](../analysis/structural/inputs/records/GMfiles/), spring assumptions and control inputs. The [record manifest](../analysis/structural/inputs/records/manifest.csv) records each file's units, time increment, number of samples and SHA-256 hash. |

The acceleration histories and period sample were supplied separately from the public VT-RSB archive. The [baseline-stiffness response archive](../analysis/structural/inputs/grid.npz) is a numerical control for the three original coordinates. The four-coordinate study is defined in [model.py](../analysis/model.py).

## Reuse and limitations

The [GNU Affero General Public License v3](../LICENSE) is retained from the upstream VT-RSB distribution. The Python implementation and analysis workflows have been adapted for the four-parameter Charleston study. The original input archives, extracted data and figure artwork retain their applicable source terms. Inclusion here does not grant additional rights to third-party materials. Confirm permission for redistribution of the separately supplied histories and period sample before public release.

The results describe idealized variations of two frames at one site. Actual redesigns can couple stiffness, strength, deformation capacity, cost and material quantities. The uncertainty ranges are illustrative. Repeated samples of the available records measure sensitivity within this suite. They provide no validation at a different site.

OpenAI GPT models assisted with Python development, manuscript preparation and figure production, building on the author's prior code and data.

# Risk-informed design space exploration in early building design

Python code, input data and numerical results for **Risk-informed exploration of trade-offs among seismic performance, cost and energy use in early building design** by **Mohsen Zaker Esteghamati**, Utah State University.

[Reproduce the study](#reproduce-the-study) · [Numerical tables](tables/) · [Figures](figures/) · [Data dictionary](docs/DATA.md) · [Analysis and figure guide](analysis/README.md) · [Sources](docs/SOURCES.md)

## How does the search change the design decision?

A four-story office building in Charleston, South Carolina, was assessed using reinforced concrete (RC) and steel moment-resisting frames (MRFs). Stiffness, yield strength and pre- and post-capping deformation capacities were varied individually and in combination. Five window-to-wall ratios were considered. The resulting **65,610 alternatives** were compared in terms of seismic loss, collapse probability, initial and life-cycle costs, embodied energy and operational energy.

[![The RC frame has the lower minimum loss at the marked limits in the restricted search. The steel frame has the lower minimum loss in the full factorial search.](docs/system-selection.png)](figures/fig_selection.pdf)

*Figure 9. Each search assessed 256 configurations per frame at a window-to-wall ratio of 22%. The circles indicate the same limits of US$9.20 million and 42 TJ. Colors identify the frame with the lower minimum expected lifetime loss ratio (ELLR).*

The example below reproduces the marked points. The restricted search examined 52 levels along five prescribed directions. The full factorial search examined all combinations of four levels.

| Search | RC minimum ELLR | Steel minimum ELLR | Lower ELLR |
| --- | ---: | ---: | --- |
| Restricted, 52 levels | 0.602% | 0.659% | RC |
| Full factorial, four levels | 0.560% | 0.523% | Steel |

These comparisons are conditional on the site, two frame archetypes, cost and energy estimates, and design alternatives examined.

## Reproduce the study

Use **Python 3.12**. The nonlinear solver runs in Python with Numba. OpenSees, MATLAB and a LaTeX installation are unnecessary. Run the commands from the repository root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py --check
```

On Windows PowerShell, activate the environment with `.\.venv\Scripts\Activate.ps1`. For matching typography, install Liberation Serif and Liberation Sans before generating figures.

### Compare the two searches

```bash
python examples/compare_systems.py --budget 9.20 --energy 42 --grid R52
python examples/compare_systems.py --budget 9.20 --energy 42 --grid F4
```

The script prints each minimum, the associated initial cost, embodied energy, four normalized parameters and configuration ID. Omit `--energy` to remove the energy limit. Run `python examples/compare_systems.py --help` for other grids and window-to-wall ratios.

### Choose a level of reproduction

| Command | What it does |
| --- | --- |
| `python reproduce.py --verify` | Verify the archived inputs, numerical outputs, tables and figure PDFs by SHA-256. Works before installing dependencies. |
| `python reproduce.py --check` | Verify the archive, check Pareto dominance and selection results, and rebuild the numerical tables in memory. |
| `python reproduce.py --smoke` | Run 2,560 nonlinear response history analyses and compare peak drifts and loss-of-resistance flags with the archive. |
| `python reproduce.py --figures` | Rebuild Figures 2–12 and Tables 2–5 and A1 from the supplied data. Figure 1 is copied as fixed artwork. |
| `python reproduce.py --recompute` | Refit the performance models from saved responses, repeat the Pareto, uncertainty and limited-data studies, and regenerate the tables and figures. The 25 backbone cases use saved assessments. |
| `python reproduce.py --simulate` | Run the complete workflow from the acceleration records, including the perturbed backbone curves and numerical checks. This is the longest run. |

The last three commands write to separate, automatically named directories under `runs/`. Each contains `analysis/`, `tables/` and `figures/`. The supplied archive is preserved. Add `--dry-run` to preview the steps. See the [analysis guide](analysis/README.md) for the input dependencies, random seeds and interpretation of the checks.

## Inspect the data directly

- [Raw inputs](analysis/structural/inputs/) include 80 synthetic acceleration histories, hazard data and calibration files.
- [Simulation archives](analysis/data/) contain peak responses, event flags and configuration-level performance estimates.
- [Analysis results](analysis/results/) include the [65,610 alternatives and their Pareto membership](analysis/results/nominal_membership.csv.gz), [system comparisons](analysis/results/system_examples.csv), [Monte Carlo draws](analysis/results/mc_draws.csv) and [screening trials](analysis/results/limited_decision_trials.csv.gz). Pandas reads the compressed CSV files directly.
- Browse the [numerical tables](tables/) and [12 figure PDFs](figures/). The [figure guide](analysis/README.md#figures) maps the original LaTeX filenames to the manuscript numbers.

**Reproducibility note.** The analyses use a median collapse roof drift ratio of 5.55% for the RC frame. The manuscript draft states 5.66%. The archived inputs and computed results are preserved. See the [parameter note](docs/DATA.md#collapse-and-loss) for the derivation.

## Citation and reuse

Please cite the accompanying study and identify the repository revision used in your work. [CITATION.cff](CITATION.cff) provides the software citation. The [source notes](docs/SOURCES.md) identify the original VT-RSB archive, the DesignSafe inventory, the period sample and the separately supplied project records. The [inherited license](LICENSE) is the GNU Affero General Public License, version 3. Check the terms applicable to each source before redistributing its data.

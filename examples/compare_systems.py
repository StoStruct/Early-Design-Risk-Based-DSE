"""Find the attainable minimum expected lifetime loss ratio for each frame."""
import argparse
from pathlib import Path
import math

import pandas as pd


DATA = Path(__file__).resolve().parents[1] / "analysis"
GRIDS = ("F3", "F4", "F5", "F9", "R17", "R52", "R129")


def positive(value):
    x = float(value)
    if not math.isfinite(x) or x <= 0:
        raise argparse.ArgumentTypeError("Please supply a positive finite limit.")
    return x


def compare(grid="F9", budget=9., energy=math.inf, wwr=22.):
    if grid == "F9":
        data = pd.read_csv(DATA / "results" / "nominal_membership.csv.gz")
        data = data.loc[data.wwr == wwr]
    else:
        if wwr != 22.:
            raise ValueError("Only the F9 archive includes other window-to-wall ratios.")
        data = pd.read_csv(DATA / "data" / f"{grid}.csv.gz")
    feasible = data[(data.cost <= budget + 1e-10) & (data.EE <= energy + 1e-10)]
    # Retain all ties, using the same precision as the Pareto comparison.
    scores = feasible.ellr.round(10)
    return feasible[scores == scores.groupby(feasible.material).transform("min")]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--budget", type=positive, default=9., help="Initial cost limit in millions of USD")
    p.add_argument("--energy", type=positive, default=math.inf, help="Embodied energy limit in TJ")
    p.add_argument("--grid", choices=GRIDS, default="F9", help="Archived structural grid")
    p.add_argument("--wwr", choices=[22., 26.5, 31., 35.5, 40.], type=float, default=22.,
                   help="Window-to-wall ratio in percent (other than 22 only for F9)")
    args = p.parse_args()
    if args.wwr != 22. and args.grid != "F9":
        p.error("Use F9 when comparing other window-to-wall ratios.")
    result = compare(**vars(args))
    cap = "unlimited" if math.isinf(args.energy) else f"{args.energy:g} TJ"
    print(f"{args.grid} | WWR {args.wwr:g}% | initial cost <= ${args.budget:g} million | embodied energy {cap}")
    print("Coordinates are normalized levels of K, F_y, theta_p and theta_pc, respectively.")
    for material, name in [("conc", "RC"), ("steel", "Steel")]:
        group = result.loc[result.material == material]
        if group.empty:
            print(f"{name}: no feasible configuration")
        for row in group.itertuples():
            theta = ", ".join(f"{x:.6g}" for x in (row.k, row.y, row.p, row.pc))
            print(f"{name}: ELLR {row.ellr:.3f}% | ${row.cost:.5f} million | "
                  f"{row.EE:.2f} TJ | ({theta}) | sid {row.sid}")
    if result.empty:
        print("No feasible design at these limits.")
    elif result.material.nunique() == 2:
        winners = result.loc[result.ellr.round(10) == result.ellr.round(10).min(), "material"].unique()
        choice = "tie" if len(winners) > 1 else {"conc": "RC", "steel": "Steel"}[winners[0]]
        print("Lower minimum ELLR:", choice)


if __name__ == "__main__":
    main()

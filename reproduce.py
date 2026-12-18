"""Check the study archive or reproduce the paper in a separate working directory."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "analysis"
CHECKSUMS = ROOT / "checksums.sha256"
JOBS = {
    "verify": "verify the data, tables and figures using only the standard library",
    "check": "verify the archive, recompute consistency checks and compare Tables 2–5 and A1",
    "smoke": "solve 32 corner designs for all 80 records and compare with the archive",
    "figures": "regenerate Figures 2–12 and the tabulated results from the archive",
    "recompute": "refit the assessments and repeat the studies using cached responses",
    "simulate": "start with the acceleration records and run the full analysis",
}


def verify():
    entries = CHECKSUMS.read_text(encoding="utf-8").splitlines()
    problems = []
    for line in entries:
        digest, name = line.split("  ", 1)
        path = ROOT / name
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
            problems.append(name)
    if problems:
        raise SystemExit("Missing or changed files:\n" + "\n".join(problems))
    print(f"Verified {len(entries)} archived files (SHA-256).", flush=True)


def stages(mode):
    if mode == "check":
        return [("check_results.py",), ("paper_tables.py", "--check")]
    if mode == "smoke":
        return [("check_solver.py",)]
    steps = []
    if mode == "simulate":
        steps.append(("model.py",))
    if mode in {"simulate", "recompute"}:
        option = ["--simulate"] if mode == "simulate" else []
        steps.extend([
            ("evaluate.py",), ("verification.py", *option), ("crosscheck.py",),
            ("structural/calibration_check.py",), ("nominal.py",), ("limited.py",),
            ("exploration.py",), ("exp_sensitivity.py",), ("backbone.py", *option),
            ("uncertainty.py",), ("system_choice.py",), ("check_results.py",),
        ])
    return steps + [("paper_tables.py",), ("concepts.py",), ("plot05.py",), ("plot_results.py",)]


def workspace(mode):
    """Copy only the dependencies of this mode. Never overwrite a previous run."""
    output = ROOT / "runs"
    output.mkdir(exist_ok=True)
    base = Path(tempfile.mkdtemp(prefix=mode + "-", dir=output))
    work = base / "analysis"
    work.mkdir()
    for script in SOURCE.glob("*.py"):
        shutil.copy2(script, work)
    skip = shutil.ignore_patterns("__pycache__", "*.pyc", "*.nbc", "*.nbi", "results")
    shutil.copytree(SOURCE / "structural", work / "structural", ignore=skip)
    (work / "structural" / "results").mkdir()
    if mode == "figures":
        for folder in ("data", "results"):
            shutil.copytree(SOURCE / folder, work / folder)
    else:
        (work / "data").mkdir()
        (work / "results").mkdir()
        shutil.copy2(SOURCE / "data" / "period_sample.csv", work / "data")
        if mode == "recompute":
            for path in (SOURCE / "data").glob("*.npz"):
                shutil.copy2(path, work / "data")
            shutil.copy2(SOURCE / "results" / "backbone_cases.csv", work / "results")
    (base / "figures").mkdir()
    shutil.copy2(ROOT / "figures" / "fig01.pdf", base / "figures")
    print("Run directory:", base, flush=True)
    return work


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    for mode, help_text in JOBS.items():
        options.add_argument("--" + mode, dest="mode", action="store_const", const=mode, help=help_text)
    parser.add_argument("--dry-run", action="store_true", help="list the steps without writing files")
    args = parser.parse_args()
    mode = args.mode
    if mode in {"verify", "check"}:
        if args.dry_run:
            print("Verify checksums")
        else:
            verify()
        if mode == "verify":
            return
    env = os.environ.copy()
    env.pop("PYTHONOPTIMIZE", None)
    env.update(OPENBLAS_NUM_THREADS="1", MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
    env.setdefault("NUMBA_NUM_THREADS", "3")
    create = mode in {"figures", "simulate", "recompute"}
    folder = workspace(mode) if create and not args.dry_run else SOURCE
    for stage in stages(mode):
        print("Running", *stage, flush=True)
        if not args.dry_run:
            subprocess.run([sys.executable, "-u", *stage], cwd=folder, env=env, check=True)
    if create and not args.dry_run:
        for ref in (ROOT / "figures").glob("*.pdf"):
            path = folder.parent / "figures" / ref.name
            if not path.is_file() or not path.read_bytes().startswith(b"%PDF-"):
                raise SystemExit(f"Missing figure or invalid PDF: {path}")
        for ref in (ROOT / "tables").glob("*.csv"):
            if (folder.parent / "tables" / ref.name).read_text() != ref.read_text():
                raise SystemExit(f"Table differs from the archived results: {ref.name}")
        print("All paper tables match the archive. Outputs:", folder.parent)


if __name__ == "__main__":
    main()

# scripts

- run_baseline.py: dev-slice baseline (train images 50,000 to 59,999).
- power_check.py: seed-count check written to results/power-check.json.
- run_extension.py: the sealed 40-run extension; refuses to run if a sealed file changed.
- analyze_extension.py: applies the sealed analysis plan, writes results/extension-summary.json.

Run from the package folder with environment/.venv/bin/python.

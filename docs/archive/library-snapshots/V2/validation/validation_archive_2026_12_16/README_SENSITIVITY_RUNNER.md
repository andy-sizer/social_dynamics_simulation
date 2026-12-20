# Archived Library snapshot: README_SENSITIVITY_RUNNER.md

**Original Library path:** `/social dynamics/V2/validation/validation_archive_2026_12_16/README_SENSITIVITY_RUNNER.md`  
**Status:** Historical snapshot. Current Git release records and controlled documents take precedence.  
**Preservation note:** Source body is retained; any former project title has been normalised to the current project name in accordance with the project naming decision.

---

# V2 sensitivity runner

## Files
- `hunter_gatherer_v2_reviewed.py` — exact reviewed V2 reference source; do not edit for sensitivity experiments.
- `sensitivity_runner.py` — separate experiment driver.
- `SCIENTIFIC_VALIDATION_PROTOCOL.md` — governing scientific protocol.

## Install
```bash
python -m pip install numpy pandas matplotlib
```

## Smoke test
```bash
python sensitivity_runner.py --runs 3 --years 5 --factors cooperation sanction_strength --output smoke_results
```

## Full first-pass screening
```bash
python sensitivity_runner.py --runs 30 --years 100 --output v2_sensitivity_results
```

Outputs include `manifest.json`, `annual_run_results.csv`, `run_level_results.csv`, `condition_summary.csv`, `paired_differences_vs_baseline.csv`, and sensitivity plots.

The first-pass runner screens implemented scalar parameters only. It does not yet implement interaction designs, Sobol indices, initial reserve-distribution experiments, or the empirical evidence review. The V2 population regulator and household-reserve proxy must be considered when interpreting results.
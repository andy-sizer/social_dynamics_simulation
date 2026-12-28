ARCHIVED LIBRARY SNAPSHOT
Original Library path: /social dynamics/V1/legacy_project_archive/historical_mixed_V1_V2_material/README_V2_corrected.txt
Status: Historical V2 archive manifest and experiment summary; not the current V2 release specification.
Migration correction: The previous Git snapshot contained only a failed-read placeholder. The original 5,762-byte Library text was recovered and restored below. The historical project title and one related phrase were normalised to the current project terminology at the user's prior direction; the archived model results and technical qualifications are otherwise retained.

--- RECOVERED AND TERMINOLOGY-NORMALISED LIBRARY CONTENT ---

# Social Dynamics Simulation — V2 corrected experimental baseline

## Package contents
- `hunter_gatherer_v2_corrected.py`: corrected V2 source.
- `test_hunter_gatherer_v2.py`: deterministic unit / invariant tests.
- `scenario_annual_results.csv`: annual observations for all nine scenarios.
- `scenario_summary.csv`: 30-run scenario means, standard deviations and approximate 95% confidence intervals.
- `paired_scenario_differences.csv`: paired contrasts using common random seeds.
- `baseline_annual_results.csv` and `baseline_annual_summary.csv`: baseline time series.
- `scenario_annual_summary.csv`: scenario-by-year means and standard deviations.
- `scenario_design.csv` and `experiment_config.json`: experiment settings.
- PNG charts: scenario contrasts and selected time trends.
- `VALIDATION_REPORT.txt`: concise validation record.

The uploaded `hunter_gatherer_v2_reviewed.py` was preserved separately and not
overwritten. V1 was not modified.

## Corrections made
1. Camp mobility now triggers reassignment only according to the configured
   probability. At mobility 0, camp membership remains fixed, except that
   demographic changes are reconciled without shuffling surviving households.
2. Reserves of extinct households return to surviving households in the same
   camp, or to other surviving households if needed. If no households survive,
   reserves are held in an explicit commons account and subsequently allocated.
3. Sanctions may draw only on reserves above both the household's immediate
   subsistence need and the configured hoarding threshold. A household is not
   sanctioned below its current need.
4. Camp shocks are normalised using population-weighted camp sizes. Increasing
   resource concentration changes distribution across camps without silently
   changing the total harvest.
5. Storage-capacity overflow and food spoilage are separately recorded.
6. A mass-balance ledger checks opening reserves plus harvest against consumption,
   spoilage, overflow and closing household/commons reserves.
7. Reserve inequality statistics are explicitly household custodial food reserves
   per household member, not total wealth or private property.

## Validation and experiment scale
- Uploaded reviewed source: syntax compilation passed; short execution test passed.
- Corrected source: syntax compilation passed; deterministic smoke execution passed.
- Full experiment: 9 scenarios × 30 independent runs × 100 years = 27,000 annual rows.
- Target population was fixed at 200 by the model's numerical regulator in every
  annual observation.
- Closing reserves were non-negative.
- Maximum absolute food mass-balance error: 1.25e-12 food units.
- Camp mobility 0 kept surviving household group membership; mobility 1
  reassigned once per year.
- Commons reserve-return tests passed.

Run tests with:
```bash
python -m unittest -v test_hunter_gatherer_v2.py
```
Run the model with:
```bash
python hunter_gatherer_v2_corrected.py --runs 30 --years 100 --population 200
```

The CI estimates use independent run-level averages (30 replicates), not annual
rows treated as independent replicates. Paired comparisons use the same seed
schedule in both scenario conditions.

## Main results
The reported means average each run's 100 annual observations, then average
across 30 independent runs.

- Baseline: household reserve Gini 0.235;
  top-decile household share 0.186;
  food insecurity 0.0000.
- Low resource abundance (0.8): Gini 0.809;
  food insecurity 0.576.
- High camp concentration (0.8): Gini 0.255;
  food insecurity 0.0009.
- Under baseline abundance, changing cooperation from 0.75 to 0 or 1 had
  virtually no effect because deficits were rare.
- No camp mobility versus full camp mobility produced only small differences in
  this abundant baseline regime.
- Under scarcity and no voluntary cooperation, introducing the protected-reserve
  sanction reduced food insecurity from
  0.614 to
  0.582.
  Reserve Gini, however, changed from
  0.794 to
  0.799.
  This is a useful distinction: the sanction reallocates reserves to cover
  current shortfalls, so food access can improve without lowering end-of-year
  inequality in retained reserves. The paired 95% intervals and raw results are
  in `paired_scenario_differences.csv`.

## Interpretation and limitations
This model still has no private productive property, alienable capital, markets,
wage labour or inheritance of private wealth. It therefore cannot yet answer
whether a market-based, private-property system emerges from those institutions. It tests how scarcity,
resource concentration, camp mobility, sharing, storage and sanctions affect
custodial food reserves in a non-private-property setting.

The baseline resource abundance of 1.65 produces almost no food insecurity but
substantial storage overflow. This points to a need for ecological calibration
of resource abundance, food units and storage capacity before interpreting the
baseline as realistic. The population is numerically stabilised at 200; this is
not a realistic demographic model. Households are persistent units, but the code does not maintain an explicit
genealogical network or parent-child links. Births are assigned to the parent's
current household; there is no model of sex-specific fertility, marriage,
adoption or household fission. The population regulator adds or removes people
to hold the target fixed, so observed population dynamics cannot be interpreted
as natural demographic outcomes. Skill transmission is a household-level
cultural rule, not genetic inheritance. The model does not represent violence,
ostracism, land tenure, political power, health or total lifetime wealth.

V2 is a corrected experimental baseline for further development, not a
definitive historical reconstruction or prediction.
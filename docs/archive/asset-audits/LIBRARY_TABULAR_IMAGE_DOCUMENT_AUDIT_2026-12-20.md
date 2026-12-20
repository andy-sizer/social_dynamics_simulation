# Library CSV, JSON, image and DOCX asset audit — 20 December 2026

**Scope:** 19 non-Markdown/non-Python/non-ZIP Library files (10 CSV, 2 JSON, 5 PNG, 2 DOCX).  
**Method:** Attempted raw-byte materialisation once per item. Six files were successfully materialised and checksummed; 13 were not exportable through the Library raw-byte route. No failed operation was retried.

## Successfully materialised assets

| Library path | Type | Size | SHA-256 | Inspection |
|---|---|---:|---|---|
| `V2/baseline_validation/baseline_run_2026_12_16/baseline_manifest.json` | JSON | 1,323 B | `a9aca8d1787e4a79e5b8a90d88321da37fdd7ffbb1e36cd8199f538646aca5a6` | Valid JSON; V2 baseline reproduction manifest; records 30 runs × 100 years, base seed and metrics. |
| `V2/baseline_validation/baseline_run_2026_12_16/baseline_summary.csv` | CSV | 3,634 B | `236aa8827d1135a3a34aa459536939c4bb929d484bf8a70ba9588e96c9243aa2` | 1 data row, 76 columns; baseline summary. |
| `V2/results/scenario_comparisons.png` | PNG | 98,690 B | `6a4a9010c65e9ab96b8161625e71e53b4d7aac18e356bbfe5281ff13395644b2` | 1,600 × 880 RGBA image. |
| `V2/validation/validation_archive_2026_12_16/SCIENTIFIC_VALIDATION_PROTOCOL.docx` | DOCX | 42,401 B | `6f151ef748a5bbd8917e47205637ccadd1bb31c8d65e8b19eda1d69e94969712` | DOCX container validated; Markdown protocol is the preferred source format. |
| `V2/V2.0.6/V2_0_6_LONG_HORIZON_PAIRED_CONTRASTS.csv` | CSV | 19,557 B | `4ed21eb8cbb20bfe0fde7b61779c7ee9ecdca4dc386249320fd9688d19d9755f` | 126 data rows, 8 columns; paired seed-block contrasts across early/middle/late windows. |
| `V2/V2.0.1/source_bundle_contents/V2_42_CELL_FACTORIAL_REANALYSIS.csv` | CSV | 1,577 B | `5e85caf16f01275c5591472ea4968b5ba702d0e54e0b6b2eaba46a8ea2dace88` | 12 data rows, 7 columns; factorial reanalysis of abundance × storage-capacity effects. |

## Duplicate comparison results

- The two Library `baseline_manifest.json` records have identical parsed text (1,323 characters).
- The two Library `baseline_summary.csv` records have identical parsed table content and the same listed file size (3,634 bytes).
- Raw-byte SHA-256 comparison of those two copies was not possible because only one copy of each could be materialised. Treat them as content-equivalent at the parsed-text level, not byte-verified.
- The two `scenario_comparisons.png` records have the same listed size (98,690 bytes), but the second copy was not materialised; byte identity remains unverified.
- The two `SCIENTIFIC_VALIDATION_PROTOCOL.docx` records have the same listed size (42,401 bytes), but the second copy was not materialised; byte identity remains unverified.

## Not materialised

The following 13 assets could not be exported as raw bytes. Their names, sizes and paths remain in the file disposition register; no checksum or content claim is made:

- `V1/legacy_project_archive/historical_mixed_V1_V2_material/annual_results.csv` (335,399 B)
- `V2/V2.0.1/source_bundle_contents/baseline_manifest.json` (1,323 B)
- `V2/V2.0.1/source_bundle_contents/baseline_summary.csv` (3,634 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/inequality_over_generations.png` (66,123 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/paired_scenario_differences.csv` (1,452 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_annual_results.csv` (6,498,762 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_comparisons.csv` (991 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_comparisons.png` (98,690 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/scenario_summary.csv` (5,758 B)
- `V2/V2.0.1/source_bundle_contents/SCIENTIFIC_VALIDATION_PROTOCOL.docx` (42,401 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/season_level_results.csv` (18,506,083 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/v2_food_security.png` (37,125 B)
- `V1/legacy_project_archive/historical_mixed_V1_V2_material/v2_inequality.png` (62,391 B)

## Storage and preservation decisions

- Small scientific CSV outputs with a clear current role may be migrated to Git once their source text can be safely exported. The V2.0.6 paired-contrast file is a useful candidate because it supports the published scientific review.
- Historical V1 CSVs, especially the 18.5 MB season-level dataset, should not be added to normal Git until provenance, duplication and ongoing scientific value are assessed.
- PNGs are presentation outputs; preserve only where they add information not already captured in reports.
- DOCX validation protocol copies are derivatives; retain Markdown as the preferred master and do not duplicate DOCX files in Git without a clear need.
- The Library remains untouched. No asset was deleted or rewritten.

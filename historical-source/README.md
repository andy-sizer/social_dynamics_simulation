# Historical Python source archive

**Purpose:** Preserve legacy Library source snapshots in Git without promoting them to the active implementation.  
**Status:** Archival only. These files are not part of the current runtime, test suite, or V2.0.6 release. No source has been copied into `implementations/python/src/`.

## Source disposition

| Archived Git path | Original Library path(s) | Size (characters) | Duplicate handling |
|---|---|---:|---|
| `historical-source/v1/hunter_gatherer_v1.py` | `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v1.py` | 9195 | Unique snapshot |
| `historical-source/v2/hunter_gatherer_v2.py` | `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2.py` | 17514 | Unique snapshot |
| `historical-source/v2/hunter_gatherer_v2_corrected.py` | `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_corrected.py` | 26456 | Unique snapshot |
| `historical-source/v2/hunter_gatherer_v2_reviewed.py` | `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_reviewed.py`; `V1/legacy_project_archive/historical_mixed_V1_V2_material/hunter_gatherer_v2_reviewed(1).py`; `V2/model/hunter_gatherer_v2_reviewed.py` | 17979 | Three Library files were exact text matches; one canonical archived copy retained |
| `historical-source/v2.0.1/sensitivity_runner.py` | `V2/validation/validation_archive_2026_12_16/sensitivity_runner.py`; `V2/V2.0.1/source_bundle_contents/sensitivity_runner.py` | 10749 | Two Library files were exact text matches; one canonical archived copy retained |
| `historical-source/v2.0.1/sensitivity_runner_v2_0_1.py` | `V2/V2.0.1/source_bundle_contents/sensitivity_runner_v2_0_1.py` | 10770 | Unique snapshot |
| `historical-source/v2.0.1/social_dynamics_v2_0_1.py` | `V2/V2.0.1/source_bundle_contents/social_dynamics_v2_0_1.py` | 19085 | Unique snapshot |
| `historical-source/v2.0.1/tests/test_v2_0_1_resource_accounting.py` | `V2/V2.0.1/source_bundle_contents/test_v2_0_1_resource_accounting.py` | 5100 | Unique snapshot |

## Duplicate verification

The 11 Library Python entries contain **8 unique text contents**. Exact text comparison found:
- Three copies of `hunter_gatherer_v2_reviewed.py` (including the `(1)` filename) are identical.
- Two copies of `sensitivity_runner.py` are identical.
- The remaining six source contents are unique.

The duplicate Library records are not deleted. Their original paths are recorded above.

## Version-control checks

The V2.0.5 and V2.0.6 Git release trees contain the current unversioned implementation under `implementations/python/`, not these legacy filenames. These snapshots are kept separately to preserve earlier development history. This does not prove no equivalent logic exists elsewhere in Git history; it does establish that these exact Library filenames are absent from the two inspected release trees.

## Preservation notes

- No historical source was executed or adopted as current code during this archive operation.
- Historical source code comments/docstrings retain their original logic and context, but the former project title phrase has been normalised to the current project name. No executable logic was changed.
- The active model remains the frozen V2.0.6 release.
- The remaining binary ZIP bundles still require manifest/content inspection before a storage decision.

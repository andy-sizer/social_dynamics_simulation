# V2.0.4 Provenance and Evidence Register
**Status:** Evidence map based on published V2.0.4 reports and archive descriptions.

| Evidence item | Supports | Qualification |
|---|---|---|
| Source package ZIP | Exact model/runner/test source for V2.0.4 | Reproduction requires extraction and environment setup |
| Experiment evidence ZIP | Manifests, checkpoints, run outputs and analysis outputs for the three stages | Verify manifest settings and file hashes before independent reuse |
| Preliminary manifest `v2_0_4_preliminary_5rep/manifest.json` | 135-run preliminary completion | 10 years; population 80 |
| Full manifest `v2_0_4_full_sensitivity/manifest.json` | 810-run full screening completion | 100 years; population 200; 30 blocks |
| Targeted interaction manifest | 2,430-run follow-up completion | 3 pairs × 3 backgrounds × 9 cells × 30 blocks |
| `paired_block_contrasts.csv` | Paired main-effect screening contrasts | Use block-level paired inference, not descriptive marginal CIs |
| Interaction contrast summaries | Targeted 3×3 interaction coefficients | Holm family is four contrasts × 12 outcomes within each pair/background |
| Test report | 23 passing tests | Does not substitute for rerunning tests independently |

## Reproduction identity
The report specifies base seed 20261120 and seed increment 7919. The complete source and evidence archives are the authoritative reproduction inputs. This document does not invent hashes, runtime measurements or software-environment details not reproduced here.


## GitHub source provenance update — 19 December 2026

The source baseline was merged through PR #1 into `main`. PR-head source commit: `d3ebb969217053bf687b088a3d8922b407306274`; merge commit: `f3af834a0f46f137d572e22b5e9e8d96129ea994`. GitHub Actions Python CI run #21 (ID `50480521370`) passed. The active source files and their verified Git blob identities are recorded in `V2_0_4_REPOSITORY_RELEASE_STATUS_2026-12-19.md`. The Library source package and experiment evidence archives remain the immutable historical source/evidence artefacts; the GitHub repository is now the active source-code home.

---

## Git archive note — V2.0.7 migration (20 December 2026)

This is a historical V2.0.4 project-control record migrated from the ChatGPT Library. Its statements about publication in the Library, pending repository actions, and version status are historical as of the dates stated in the body; they are not current project status. The Git repository is now the canonical home for project records. Preserve this record for provenance; do not treat it as authorisation to modify the frozen V2.0.4 baseline.

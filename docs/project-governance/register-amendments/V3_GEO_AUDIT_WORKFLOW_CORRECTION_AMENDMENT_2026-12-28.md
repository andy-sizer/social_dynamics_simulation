# V3 Geospatial Binary Licence Audit — Workflow Correction Amendment

**Document ID:** V3-GEO-AUDIT-WF-001  
**Date:** 28 December 2026  
**Status:** Correction merged into PR #84; corrective CI passed; audit remains NOT CLEARED  
**Related:** PR #84 and corrective PR #85  
**Repository:** `andy-sizer/social_dynamics_simulation`

## 1. Failure recorded

PR #84 introduced a reproducible Linux x86_64 / CPython 3.13 wheel-evidence workflow. Its first run, GitHub Actions run `52225867457` (job `161502214596`), completed the wheel download, metadata/licence/native-binary inventory, auditwheel inspection and candidate-stack installation stages. The runtime-reporting step then failed because it called:

```python
pyogrio.show_versions()
```

Pyogrio 0.13.0 does not expose that module-level function. The resulting `AttributeError` terminated the job. The `if: always()` upload step nevertheless preserved the partial evidence artifact.

## 2. Accepted correction

The user accepted the recommendation to retain the candidate dependency set and correct only the audit script. The unsupported call was removed and replaced with documented Pyogrio runtime attributes:

```python
print("Pyogrio GDAL:", pyogrio.__gdal_version_string__)
print("Pyogrio GDAL GEOS:", pyogrio.__gdal_geos_version__)
```

The existing package/runtime reporting for NumPy, Rasterio, Shapely, pyproj and GeoPandas remains in place. The attributes are documented in the Pyogrio 0.13.0 API reference.

No dependency versions, production source code, scientific design or permanent dependency approval were changed.

## 3. GitHub implementation and verification status

- PR #84 remains open and unmerged; its branch is `v3.0.4-geospatial-binary-licence-audit-workflow`.
- Corrective PR #85: https://github.com/andy-sizer/social_dynamics_simulation/pull/85
- PR #85 branch: `v3.0.4-fix-pyogrio-runtime-audit`
- Corrective commit: `bb12badf64f127839c1a024f019adcf511a286fb`
- PR #85 was deliberately stacked on PR #84's branch so the workflow definition introduced by PR #84 was available to execute the correction's pull-request check.
- Corrective Actions run `52227546004` completed successfully. All nine substantive steps passed, including wheel download, metadata/licence/native-binary inventory, `auditwheel`, candidate-stack installation/runtime reporting, and evidence-artifact upload.
- At the user's explicit direction, PR #85 was merged into PR #84 (not into `main`) using a merge commit. Merge commit: `f8754482e12391db02d51baf466d9fbea652210e`.
- PR #85 is now closed as merged. PR #84 remains open, with its head updated to the merge commit and the Pyogrio correction included.
- The Actions run that passed was the PR #85 validation run. A separate post-merge run against the updated PR #84 head has not yet been verified.

## 4. Interpretation and continuing controls

The initial failure was a workflow API-usage defect, not evidence of geospatial dependency incompatibility. The corrected workflow completed successfully on PR #85 and uploaded the full evidence artifact. The PR #84 branch now contains that correction; a post-merge validation run on the updated PR #84 head remains to be checked.

The candidate versions remain candidates, not approved production pins. The audit status must remain **NOT CLEARED** until the full transitive/native component inventory, licence texts, GDAL driver/build details, approved GEOS/libgfortran exceptions, and unresolved GPL-family or proprietary components have been manually reviewed and documented.

PR #85 was merged into PR #84 only. PR #84 was not merged into `main`. No release or tag was created. V1 and V2 were not changed.

## 5. Required next actions

1. Verify whether GitHub Actions has run successfully against the updated PR #84 head (`f8754482e12391db02d51baf466d9fbea652210e`).
2. Inspect the generated evidence artifact and runtime report as a separate audit-review task.
3. If any further CI failure occurs, diagnose it from the actual job log before changing dependencies or broadening scope.
4. Keep the licence audit NOT CLEARED pending manual review of all required licence and native-component evidence.

## 6. Register amendment

This amendment is a document-control record for V3-DOC-007 and V3-DEC-REG-001. It records an engineering workflow correction and verification state only; it adds no scientific decision, no permanent dependency approval and no implementation authorisation.

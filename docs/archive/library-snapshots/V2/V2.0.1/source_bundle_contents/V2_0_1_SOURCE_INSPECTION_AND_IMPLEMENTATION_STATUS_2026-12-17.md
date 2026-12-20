# Archived Library snapshot: V2_0_1_SOURCE_INSPECTION_AND_IMPLEMENTATION_STATUS_2026-12-17.md

**Original Library path:** `/social dynamics/V2/V2.0.1/source_bundle_contents/V2_0_1_SOURCE_INSPECTION_AND_IMPLEMENTATION_STATUS_2026-12-17.md`  
**Status:** Historical snapshot; later Git records supersede old status claims. Former project title normalised.

---

# V2.0.1 source inspection and implementation status — 17 December 2026

**Status:** All four source texts inspected; raw-byte access failed again; no code changes or execution claimed.  
**Applies to:** V2.0.1 only. V1, reviewed V2 and historical archives remain unchanged.

## Files inspected

The following four complete source texts were read through the Files service:
- `README_V2_0_1.md` (59 lines)
- `social_dynamics_v2_0_1.py` (436 lines)
- `test_v2_0_1_resource_accounting.py` (114 lines)
- `sensitivity_runner_v2_0_1.py` (242 lines)

The README records seven prior passing deterministic tests and a prior 2-run × 3-year cooperation smoke test. These are claims in the source documentation, not newly executed results in this continuation.

## Latest raw-byte access attempt

Direct reads of the four supplied `/mnt/data/...` paths failed with `FileNotFoundError` in the Python runtime. The container runtime also confirmed that the paths were not present. An authorised `files.materialize` request using the exact four source file IDs failed for all four with:

`This Project file does not have an authorized raw-byte materialization path.`

No source was reconstructed from extracted text. No source code was edited, compiled or executed. This preserves byte-level provenance.

## Refined implementation notes

### FIX-001 — Mobility and camp continuity

In `run_one`, camp assignment occurs at the beginning of each year when `year == 1` or the mobility probability is met. A second unconditional `assign_camps(...)` occurs after the demographic update every year. This second call defeats the mobility control.

Correction must remove the unconditional random reshuffle while keeping the `camps` working structure synchronised with current households. Existing households must retain their camp assignment when no mobility event occurs. If a new household is created in an edge case, it needs a documented camp-placement rule that does not reshuffle all existing households.

Tests should verify:
- mobility 0 preserves every surviving household's camp across years;
- mobility 1 triggers reassignment at every eligible annual decision;
- intermediate probabilities behave reproducibly under fixed seeds and at the expected frequency over many runs;
- demographic changes do not leave stale or missing household IDs in the camp lists.

### FIX-002 — Population-weighted camp-shock normalisation

The current code divides `camp_shocks` by their unweighted arithmetic mean, then calculates each camp's local pool as `supply * camp_shocks[ci] * camp_people`.

For a fixed aggregate supply, compute camp populations first and normalise by the population-weighted mean shock:

`weighted_mean = sum(shock[i] * camp_population[i]) / sum(camp_population)`

Then divide each shock by `weighted_mean`. Empty camps have zero weight; handle the all-empty case without division by zero. With this definition, the population-weighted mean multiplier is one and the aggregate camp resource pool remains `supply * total_population`, subject to floating-point tolerance.

Tests should include unequal camp sizes, equal camp sizes, empty camps, zero total population, and multiple concentration levels. The test should compare the aggregate resource pool before household-level capacity clipping, consumption and spoilage.

### FIX-003 — Commons ledger annual output

The model currently appends annual rows before calling `pop.update_demography()`. The commons ledger can increase during that demographic update when all households become extinct. Add a `commons_store` annual output with an explicit timing definition. Prefer recording it after the demographic update, or otherwise clearly label it as pre-demography and add a post-demography field so a final-year transfer is not hidden.

Add `commons_store` to runner `METRICS`, run-level endpoint/time-average summaries, CSV outputs, and manifest metric definitions. Keep the ledger separate from household reserves and do not imply it is consumable or allocated to households.

Tests should force a total-extinction event during demographic update and confirm the same year's post-demography annual output captures the ledger.

### FIX-004 — Multifactor sensitivity programme

The existing runner is OAT: it runs a baseline plus five levels for each selected factor separately. It does not estimate interactions.

The approved multifactor programme should have distinct, named stages:
1. A documented screening design across the implemented scalar factors, using a defensible fractional-factorial or other designed design matrix rather than a full five-level factorial over all 12 factors.
2. Targeted factorial experiments for the protocol's specified interactions:
   - cooperation × resource scarcity;
   - cooperation × sanctions;
   - predictability × storage capacity;
   - mobility × camp-level concentration;
   - mortality × birth probability.
3. Scarcity × initial resource inequality remains out of scope until a separate, documented initial-inequality mechanism exists.

The runner should store design rows, factor coding and levels, condition identifiers, common seeds, source hash, baseline configuration, run-level and annual results. Analysis must use runs as independent experimental units, estimate main effects and interaction terms, report effect sizes and uncertainty, include paired comparisons where appropriate, and apply multiplicity control or label exploratory analyses. Use bootstrap or distribution-aware intervals for skewed/bounded outcomes. Do not claim a full sensitivity programme from a smoke test.

## Verification and packaging still outstanding

- No source edits made.
- No new regression tests added.
- Existing seven tests not rerun.
- No Python compile, CLI, smoke, integration or simulation run performed.
- No corrected ZIP created.
- No old archive, V1 or reviewed V2 file modified.

## Required next step

The original four source files must be made available as actual raw files in an authorised working location. A single ZIP containing the four exact files may be a practical upload alternative. Once raw bytes are available, work can proceed on a separate corrected working copy, followed by tests, smoke/integration checks, ZIP creation, hash verification, Library upload and read-back.

## Persistent decision status

The four corrections were explicitly approved by the user on 17 December 2026 and are specified in `V2_0_1_APPROVED_CORRECTION_SCOPE_2026-12-17.md`. The authoritative V2 decision/requirements register has not yet been located or updated; registration remains pending. This report records source inspection and the current blocker, not successful implementation.
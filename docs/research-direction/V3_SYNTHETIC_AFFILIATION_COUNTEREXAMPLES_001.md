# V3 Synthetic Social-Affiliation Counterexamples 001

**Status:** Synthetic diagnostic suite; scenario labels are stipulated, not empirical facts.
**Date:** 21 December 2026
**Related:** Affiliation Experiment Harness 001; API-02; V3 group/party lifecycle proposal.

## Purpose

Test whether an association-only screening rule can distinguish recurring co-presence from persistent social affiliation. The suite deliberately separates stipulated social conditions from the evidence available to the H1 policy. It is a falsification-oriented software probe, not a calibration dataset.

## Six counterexamples

| Scenario | Stipulated context | Persistent affiliation expected? | What it challenges |
|---|---|---:|---|
| Frequent incidental association | Repeated shared routine; no cooperation | No | Association-only false positive |
| Rare cooperation | Infrequent encounters; consequential reciprocal aid | Yes | Association-only false negative |
| Kinship without affiliation | Kin encounter often but do not maintain persistent affiliation | No | Kinship is not sufficient |
| Strong non-kin relationship | Repeated association plus care/cooperation | Yes | Kinship is not necessary |
| Fission-fusion party switching | Persistent community tie despite intermittent party co-participation | Yes | Party association is not community membership |
| Sparse social tie | One occasional meaningful tie in a low-density network | Yes | Sociality need not imply a cohesive group |

## Initial result under H1

Using the default screen (minimum three opportunities; association rate at least 0.6):

- Frequent incidental association is flagged although affiliation is stipulated absent.
- Rare cooperation is not flagged because there are too few opportunities.
- Kinship with high association is flagged despite stipulated absence of persistent affiliation.
- A strong non-kin relationship is flagged.
- Intermittent party association is not flagged despite stipulated persistent community affiliation.
- A sparse meaningful tie is not flagged.

This is the intended result of a counterexample suite: it exposes the narrow scope and predictable failure modes of H1. It does not establish that the stipulated cases describe any particular animal or human population.

## Scientific interpretation

The current evidence ledger measures observed association conditional on recorded opportunities. It does not yet represent cooperation, care, kinship, recognition, avoidance, relationship quality, party identity or community membership as observed event streams. The context labels in this suite are scenario annotations, not evidence consumed by H1.

The false positives and false negatives are therefore diagnostic warnings against equating recurrent association with affiliation. They motivate richer, separately measured evidence dimensions and explicit temporal/group-level reasoning. They do not justify immediately replacing H1 with a more complicated universal rule.

## Next steps

1. Decide whether to add typed interaction observations (cooperation, care, conflict, avoidance, neutral association) as independent evidence, rather than a single boolean.
2. Specify how opportunity duration, unequal observation effort and missing observations affect denominators.
3. Define a separate temporal-persistence diagnostic, without automatically translating it into group membership.
4. Build multi-individual synthetic networks for fission-fusion and sparse-network cases.
5. Compare candidate policies against the same scenarios and report confusion patterns and sensitivity to thresholds.
6. Seek empirical comparative datasets only after operational definitions and sampling requirements are clear.

No scientific mechanism is accepted by this document.

 
## Observed H1 counterexample outputs

With the default H1 screen (minimum three opportunities; association rate at least 0.6), the six synthetic cases produce:

| Scenario | Opportunities | Associations | Rate | H1 candidate? | Stipulated persistent affiliation? | Diagnostic |
|---|---:|---:|---:|---:|---:|---|
| Frequent incidental association | 5 | 5 | 1.00 | Yes | No | False positive |
| Rare cooperation | 2 | 1 | 0.50 | No | Yes | False negative |
| Kinship without affiliation | 4 | 3 | 0.75 | Yes | No | False positive; H1 does not use kinship |
| Strong non-kin relationship | 4 | 3 | 0.75 | Yes | Yes | Agreement |
| Fission-fusion party switching | 5 | 2 | 0.40 | No | Yes | False negative |
| Sparse social tie | 5 | 1 | 0.20 | No | Yes | False negative |

These outputs are mechanically implied by the stipulated scenario sequences and current H1 threshold. They are not empirical rates or estimates of real social systems. The test suite confirms 12 scenarios/API tests and 100% line and branch coverage for the scenario runner.


## Scope clarification

The current fission-fusion and sparse-network cases are dyadic counterexample proxies only. They encode intermittent pairwise association and stipulated context labels; they do not yet instantiate multiple individuals, explicit party rosters, overlapping parties, group membership intervals, network density, or party switching events. The names describe the conceptual challenge each proxy is intended to flag, not a claim that the full social structure has been simulated. A later multi-individual network fixture is required before those cases can be treated as structural fission-fusion or sparse-network tests.

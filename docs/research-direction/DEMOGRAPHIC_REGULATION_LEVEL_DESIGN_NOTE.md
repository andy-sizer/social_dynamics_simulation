# Demographic regulation: level of intervention and experimental interpretation

**Date of source discussion:** 20 December 2026  
**Status:** Provisional research/design note; no implementation change authorised.  
**Scope:** Interpretation of the V2.0.6 regulated model and design of future counterfactual experiments.

## The modelling concern

The V2.0.6 demographic regulator operates on the global population total. The project owner questioned whether this is the right level at which to represent social and demographic processes, suggesting that household or extended-family processes may be a more meaningful level for future modelling.

The concern is not simply that the regulator should be replaced by a household-level regulator. A household-level external regulator, household decisions and natural demographic processes are different kinds of mechanisms and must not be conflated.

## What the current implementation does

In the V2.0.6 implementation, natural ageing, births and deaths occur before the fixed-target regulator. The regulator then adds age-zero individuals to randomly selected surviving households until the target is reached, or randomly removes individuals when population exceeds the target. If no household survives and an addition is required, a new household is created. Empty households are removed during reserve reconciliation.

This means the regulator affects age structure, household membership and future demographic events as well as total population. It is an intervention, not a neutral numerical correction.

## Three analytically distinct processes

1. **Natural demographic and household processes:** ageing, births, deaths, household survival, and any future household formation, splitting, merging or migration. These should determine population outcomes in an unregulated baseline.
2. **Household/family decisions and adaptations:** actions taken by household or kin-network members, such as resource sharing, residence changes, cooperation, dispersal or reorganisation. These are endogenous social mechanisms.
3. **External interventions:** actions by a community, institution or authority that target selected households or families. These require an explicitly identified actor, eligibility rule, selection mechanism, timing, purpose and behavioural pathway.

Global population control may remain useful as an experimental control or treatment for comparison, but must not be treated as the natural demographic process.

## Interpretation of existing results

The long-horizon V2.0.6 experiments show that population stability under the tested settings is imposed by the fixed-target regulator; natural demographic flows alone produce net decline. The regulator also changes household composition. These results remain valid descriptions of the regulated implementation and must not be re-labelled as emergent demographic equilibrium.

Household extinction in an unregulated experiment should be recorded as an outcome, including absorbing extinction where appropriate. Inequality measures undefined after extinction should be marked not applicable, not zero.

## Provisional research direction

- Preserve the V2.0.6 implementation and its published results as a frozen scientific baseline.
- Design an explicitly unregulated counterfactual with transparent extinction handling.
- If household/family-level interventions are studied, separate endogenous household decisions from external interventions.
- Define actor, target unit, eligibility/selection, mechanism, timing, outcomes and counterfactual before implementation.
- Do not assume that household-level regulation is automatically more realistic or scientifically preferable than global regulation; compare explicit hypotheses.
- Keep kin networks, social groups and residential/resource-sharing households distinct. Kin may span households, and group membership need not be determined by kinship.

## Open question

When discussing a household/family-level intervention, does it mean decisions made by the household or kin network itself, or an external authority acting on selected households? These may both be worth modelling, but they are separate mechanisms and experimental factors.

No code, model rules, random-number calls, transition order or V2.0.6 release artefacts are changed by this note.

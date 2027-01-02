# Scientific Fidelity and Simulation Scale

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-FIDELITY-001  
**Version:** 0.1  
**Status:** PROPOSED — guiding scientific and modelling principle; no process-specific fidelity level approved  
**Date:** 2 January 2027  
**Authority:** Scientific guidance only; subordinate to explicit owner decisions and the approved scientific model specification

## 1. Purpose

The simulator is intended to support simulations that may differ greatly in spatial extent, duration, temporal resolution, process coverage and research purpose. Scientific fidelity must therefore be assessed in relation to the question a simulation is intended to answer. It should not be assumed that every represented process requires the highest available physical or empirical accuracy in every run.

This principle is especially important as the simulator broadens its environmental event coverage and begins to support larger, longer-running simulations. Those capabilities should be explored before committing to a uniform fidelity target. Experience with a wider range of simulation scales and purposes will provide a basis for deciding where additional scientific detail is valuable.

## 2. Scale- and purpose-dependent fidelity

A process can be represented at different levels of fidelity, provided that the representation is scientifically defensible, its limitations are explicit, and it is adequate for the intended analysis.

For example, a regional or global 100-year run (ROM) investigating long-term demographic, ecological, economic or social dynamics may include a three-day flood. If the research question concerns long-run population or settlement consequences, a reasonable estimate of the flood's effects may be more useful and proportionate than a computationally expensive, highly detailed hydraulic reconstruction. The latter may add little to the conclusions being investigated.

The judgement changes when the research question concerns short-term flood dynamics, evacuation, infrastructure failure, inundation pathways or other outcomes that depend directly on the physical details of the event. In those cases, a coarse effect estimate may be inadequate.

The required fidelity is consequently a function of at least:

- the scientific question and intended outputs;
- spatial and temporal scale of the simulation;
- the process's causal importance to those outputs;
- the sensitivity of conclusions to process detail and parameter uncertainty;
- available evidence for calibration, validation or qualitative comparison;
- computational cost and the opportunity cost of additional detail.

## 3. Fidelity is not the same as scientific integrity

Scale-appropriate simplification is not permission to make unsupported claims. A lower-fidelity representation must still:

- preserve the causal features material to the intended question;
- use defensible assumptions and parameter ranges;
- expose uncertainty and known limitations;
- distinguish estimated effects from resolved physical processes;
- avoid implying empirical validation that has not been established;
- permit higher-fidelity alternatives where a later question requires them.

A model should not silently substitute a convenient approximation for a process whose omitted behaviour could materially change the result.

## 4. A candidate fidelity assessment framework

When the project is ready to assess fidelity requirements, each process should be evaluated against the intended simulation classes and research questions. A useful assessment should distinguish:

1. **Effect-level representation:** estimate consequential outputs or impacts without resolving the full underlying physical process.
2. **Process-informed representation:** resolve the dominant causal mechanisms at a simplified or reduced order, retaining relevant spatial and temporal structure.
3. **Detailed process representation:** resolve the physical or biological dynamics at finer spatial and temporal scales, where supported by suitable evidence and justified by the research question.

These are candidate descriptive tiers, not approved mandatory classes. A process may need different tiers in different simulation configurations. Hybrid simulations may combine tiers across processes or regions, but interfaces and uncertainty propagation must be explicit.

## 5. Assessment sequence

The project should not settle universal fidelity requirements prematurely. The proposed sequence is:

1. broaden the environmental event families the simulator can represent;
2. examine larger simulations, including long-duration and large-region runs;
3. identify the research questions and outputs for representative simulation classes;
4. determine which process details materially affect those outputs;
5. compare simplified estimates with more detailed representations where feasible;
6. assess sensitivity, uncertainty, evidence quality and computational cost;
7. record justified fidelity requirements per process and simulation purpose.

This sequence does not prevent the project from defining minimum correctness, conservation, determinism, provenance or software-contract requirements during implementation. Those requirements remain necessary at every fidelity level.

## 6. Implications for environmental hazards

Environmental hazards should not be assigned one universal fidelity target. For example, a short-lived flood in a century-scale social simulation may be represented through estimated exposure and consequences, while a flood-focused study may require spatial rainfall, runoff, routing, inundation and time-resolved impact processes.

The same reasoning applies to volcanic activity, drought, typhoons/tropical cyclones and tornadoes, as well as subsequent hazard families such as earthquakes and tsunamis. The appropriate representation depends on the question, scale, available evidence and sensitivity of the outcomes—not simply on the complexity of the real-world phenomenon.

Compound and cascading effects still need coherent causal treatment. A simplified hazard representation must not create contradictions with the environmental state or with other processes it interacts with.

## 7. Decision boundary

This document records a guiding principle for future scientific assessment. It does not approve specific process models, fidelity tiers, numerical resolutions, parameter values, validation standards or computational shortcuts. Those decisions should be made after broader event capability and larger simulation behaviour have been examined, and should be recorded with their intended scope and evidence.

Scientific accuracy remains essential. The objective is to apply effort where accuracy makes a material difference to the scientific conclusions, while keeping uncertainty and limitations visible.

# V3.0.2 — Comparative Review of Multi-Level Models and Time-Advancement Approaches

**Document ID:** V3-ARCH-REVIEW-001  
**Requirement:** V3-ARCH-TIME-001  
**Status:** Initial comparative review completed; architectural choice deliberately deferred for user deliberation  
**Target:** V3.0.2  
**Review date:** 23 December 2026

## 1. Executive findings

1. Multi-level agent-based modelling is established, although methodologically diverse. Precedents explicitly represent intermediate organisational levels, aggregation/disaggregation, demographic hierarchies, nested social groups and cross-level feedback.
2. Multi-timescale modelling is also established. Relevant models use monthly, annual, generational and event-based representations. No universal convention emerges.
3. Organisational levels and temporal scales are independent. A group process may be rapid; an individual life history may span decades; a population event may be abrupt; a cultural tradition may persist for generations.
4. No reviewed source provides a complete architecture for long-term human social evolution. SDS's potential contribution is disciplined integration, not the invention of multi-level or multi-timescale modelling.
5. No scheduler is selected. A hybrid scheduler is a plausible candidate for further design, not a recommendation or decision.

## 2. Comparative literature

### 2.1 Mathieu, Morvan and Picault (2018) — multi-level design patterns

Philippe Mathieu, Gildas Morvan and Sébastien Picault, “Multi-level agent-based simulations: Four design patterns,” *Simulation Modelling Practice and Theory* 83 (2018), 51–64. https://doi.org/10.1016/j.simpat.2017.12.015

The paper proposes four reusable patterns for entities at different, coupled abstraction/organisation levels. It makes micro-to-macro aggregation and macro-to-micro disaggregation explicit. **SDS lesson:** specify which level owns each state, how aggregates are derived, and how higher-level conditions feed back. This is a general design paper, not a human-evolution model or scheduler prescription.

### 2.2 Brugière, Nguyen-Ngoc and Drogoul (2022) — multi-level ABM review

A. B. Arthur Brugière, Doanh Nguyen-Ngoc and Alexis Drogoul, “Handling multiple levels in agent-based models of complex socio-environmental systems: A comprehensive review,” *Frontiers in Applied Mathematics and Statistics* 8 (2022), 1020353. https://doi.org/10.3389/fams.2022.1020353

Reviews diverse multi-level approaches in socio-environmental ABM. The field has multiple proposals rather than one settled formalism. **SDS lesson:** define whether a “level” means scale of analysis, abstraction, nested organisation, resolution or an interacting subsystem; these are not interchangeable.

### 2.3 Sun et al. (2026) — intermediate levels

Zhanli Sun et al., “Multi-level agent-based modelling of social-ecological systems: Bridging the gap between the micro and macro levels,” *Socio-Environmental Systems Modelling* 8 (2026), 18914. https://doi.org/10.18174/sesmo.18914

Argues that many models focus on micro interactions and macro aggregates while omitting intermediate-level processes. **SDS lesson:** avoid jumping directly from individuals to populations. Relationships, task groups, persistent groups, communities and coalitions may have their own dynamics. Do not convert these into a universal hierarchy.

### 2.4 Silverman et al. (2013) — demography and social simulation

Eric Silverman, Jakub Bijak, Jason Hilton, Viet Dung Cao and Jason Noble, “When Demography Met Social Simulation,” *Journal of Artificial Societies and Social Simulation* 16(4) (2013), 9. https://doi.org/10.18564/jasss.2327

A proof-of-concept ABM integrates behavioural mechanisms with empirical demographic elements and studies linked lives across individuals, households and populations, using statistical emulation for parameter/output uncertainty. **SDS lesson:** preserve links across life histories, intermediate structures and population change; distinguish calibration, behavioural explanation and prediction. Modern UK household assumptions are not transferable to prehistory.

### 2.5 Fogarty, Creanza and Feldman (2013) — cultural-demographic feedback

L. Fogarty, N. Creanza and M. W. Feldman, “The role of cultural transmission in human demographic change: an age-structured model,” *Theoretical Population Biology* 88 (2013), 68–77. https://doi.org/10.1016/j.tpb.2013.06.006

An age-structured theoretical model examines how stipulated cultural traits affecting survival/fertility can affect birth rates, age structure and growth, comparing vertical, oblique and horizontal transmission. **SDS lesson:** cultural and demographic processes may feed back over generations. The model does not prove that a particular historical practice caused demographic change.

### 2.6 ArchMatNet — Bischoff and Padilla-Iglesias (2023)

Robert J. Bischoff and Cecilia Padilla-Iglesias, “A description and sensitivity analysis of the ArchMatNet agent-based model,” *PeerJ Computer Science* 9 (2023), e1419. https://doi.org/10.7717/peerj-cs.1419

Spatial ABM with individuals in camps nested within bands; includes hunting, visiting, seasonal aggregation, trading, cultural transmission and migration. Its documented time step is monthly. Later work shows daily mobility, seasonal aggregation and migration can affect how well archaeological material networks recover social networks. **SDS lesson:** useful precedent for nested groups, mobility and the distinction between actual social relations and archaeological proxies. Its group structure and monthly step are not universal. Published sensitivity work substantially uses OFAT, unlike SDS's preferred interaction-aware factorial approach.

### 2.7 Premo and Kuhn (2010) — local extinction and cultural diversity

Luke S. Premo and Steven L. Kuhn, “Modeling Effects of Local Extinctions on Culture Change and Diversity in the Paleolithic,” *PLOS ONE* 5(12) (2010), e15582. https://doi.org/10.1371/journal.pone.0015582

Spatial ABM explores how local subpopulation extinction within a persistent metapopulation affects cultural diversity, differentiation and cumulative change. It distinguishes equilibrium/non-equilibrium and discusses archaeological time averaging. **SDS lesson:** local group loss and population persistence are different processes; long-term cultural patterns may reflect demographic turnover. Findings remain conditional on an abstract model's assumptions.

### 2.8 Nguyen, Howick and Megiddo (2024) — hybrid simulation

Le Khanh Ngan Nguyen, Susan Howick and Itamar Megiddo, “A framework for conceptualising hybrid system dynamics and agent-based simulation models,” *European Journal of Operational Research* 315(3) (2024), 1153–1166. https://doi.org/10.1016/j.ejor.2024.01.027

Provides a framework for conceptualising hybrid simulation combining ABM, discrete-event simulation and system dynamics. **SDS lesson:** specify why each modelling method is needed and how state and causality cross between them. Combining paradigms is distinct from combining periodic updates and an event queue in one scheduler.

### 2.9 Andersson and Czárán (2023) — social-protocell hypothesis

Claes Andersson and Tamás Czárán, “The transition from animal to human culture—simulating the social protocell hypothesis,” *Philosophical Transactions of the Royal Society B* 378 (2023), 20210416. https://doi.org/10.1098/rstb.2021.0416

ABM implements a specific hypothesis involving social communities, group behaviour, social learning and ecological competition; individuals have life cycles and traditions/community processes are represented. **SDS lesson:** illustrates coupling of life histories, community-level processes, ecology and cultural persistence. Its group-level inheritance and selection claims are substantive, contested hypotheses, not neutral architecture.

### 2.10 Neolithic expansion examples (2024–2025)

“Interbreeding between farmers and hunter-gatherers along the inland and Mediterranean routes of Neolithic spread in Europe” (2024), https://doi.org/10.1038/s41467-024-51335-4; and “Modeling the European Neolithic expansion suggests predominant within-group mating and limited cultural transmission” (2025), https://doi.org/10.1038/s41467-025-63172-0.

Examples use different temporal representations: one uses a generation as its step; the 2025 spatial ABM uses annual steps and overlapping generations, with individuals persisting across years. **SDS lesson:** generation-based and annual life-history models encode different assumptions. Overlapping generations avoid forcing a population to age/reproduce in lockstep. Neither temporal choice is universally correct.

## 3. Cross-study synthesis

**Established:** multi-level coupling; intermediate organisational processes; demographic ABM; age-structured cultural transmission; spatial archaeological ABM; monthly, annual and generation-based steps; hybrid simulation methods.

**Not established:** a universal social-level ontology; one nested hierarchy of camps/households/bands/communities/institutions; a unique causal explanation for archaeological patterns; a universal time step; or a ready-made integrated architecture for SDS.

**Implications to investigate:** distinguish entity identity, organisational level and analytical aggregation; model relationships/intermediate structures explicitly where justified; specify state ownership, aggregation and feedback; separate life histories, group persistence, population change, cultural persistence and environmental processes; distinguish simulated events from archaeological observation windows; preserve uncertainty and alternative mechanisms.

## 4. Time-advancement comparison

### Fixed-step

Advance by a fixed interval and update scheduled processes at each step. Processes can have different activation frequencies, but schedules and ordering must be explicit.

**Strengths:** simple global clock; transparent update cycle; convenient for regular environmental/demographic processes and observation windows; useful reference scheduler.

**Risks:** small steps waste work; large steps miss or distort events; simultaneous updates can be order-dependent; events between boundaries may be rounded or collapsed; a single global step can impose inappropriate frequencies; coarse steps create aliasing and false synchrony.

**Best fit:** processes regular or continuous enough for a justified resolution. **Tests:** compare multiple resolutions, update orders and event placement; measure sensitivity/convergence of important outputs.

### Event-driven

Maintain a future-event queue and advance to the next scheduled event.

**Strengths:** efficient during long inactive periods; natural for irregular discrete transitions; explicit event times and causal sequences.

**Risks:** requires robust tie-breaking, same-time ordering, cancellation/rescheduling and replay; periodic/continuous processes still need evaluation; queues can become costly; not every social process is an instantaneous event; event ontology can constrain the model.

**Best fit:** sparse, irregular discrete events with well-defined semantics. **Tests:** simultaneous events, deterministic tie-breaks, cancellation/rescheduling, causal ordering and replay; compare with a fine-step reference where meaningful.

### Hybrid scheduler

Combine a future-event queue with periodic or multi-rate updates.

**Strengths:** can represent irregular events alongside slower periodic processes; may avoid updating every entity at the smallest interval; can support regular environmental/observation windows with event-based life histories.

**Risks:** boundary ordering (event before/after periodic update), hidden synchronisation, duplicated/omitted updates, more difficult verification and reproducibility. Do not confuse this with hybrid modelling paradigms (ABM + DES + system dynamics).

**Best fit:** only where both irregular discrete events and periodic processes are genuinely required. **Tests:** event/periodic boundary ordering, replay, multi-rate interactions, scheduler comparisons and output sensitivity.

| Criterion | Fixed-step | Event-driven | Hybrid |
|---|---|---|---|
| Regular processes | Strong | Recurring events needed | Strong |
| Irregular events | Placement/substeps needed | Strong | Strong |
| Long inactive intervals | Potentially wasteful | Efficient | Potentially efficient |
| Continuous change | Resolution approximation | Requires approximation/solver | Can combine |
| Same-time ordering | Update-cycle rules | Queue tie-breaks | Both |
| Reproducibility | Relatively straightforward with controlled order | Requires deterministic queue | Requires both |
| Complexity | Lowest | Moderate/high | Highest |
| Main risk | Coarse-step artefacts | Event ontology/queue errors | Boundary ambiguity/coupling |

## 5. Three different notions of time

- **Process time:** temporal semantics of the phenomenon (interaction, life history, group persistence, environmental change).
- **Scheduler time:** computational mechanism deciding when code runs.
- **Observation time:** intervals/windows at which outputs are measured or aggregated.

An annual observation window does not require annual process updates. A monthly scheduler does not make every phenomenon monthly. Archaeological assemblages may aggregate activity over long intervals and must not be mistaken for contemporaneous social networks.

## 6. Provisional assessment — no selection

A hybrid scheduler deserves detailed examination because SDS may eventually represent irregular events, overlapping life histories, slower environmental processes and long observation windows. Selecting it now would be premature because the process inventory, event rates, continuity assumptions and computational constraints are not yet specified. A fixed-step reference scheduler may aid verification; event-driven handling may suit sparse event processes. SDS may need process-specific scheduling without one global paradigm.

No approach is universally more accurate or faster. Performance depends on event density, update cost, population size, queue overhead and process semantics.

## 7. Deliberation questions

1. One canonical model-time axis with process-specific schedules, or explicitly coupled temporal subsystems?
2. Which processes are continuous, periodic, event-based or mixed?
3. Retain a fixed-step reference scheduler if a hybrid scheduler is later selected?
4. Which event-ordering/simultaneity rules are global versus process-specific?
5. How represent overlapping life histories, generations and group persistence without a universal generation clock?
6. What minimum resolution preserves the phenomena SDS intends to study?
7. Which observations require time-window aggregation, distinct from model state?
8. What evidence/performance thresholds should govern update skipping, batching or multi-rate scheduling?

## 8. Approval boundaries

This review selects no scheduler, defines no final organisational ontology, and approves no substantive mechanism (including births, deaths, migration, reproductive strategies, gender roles, language, trade, warfare, institutions or cultural-learning rules). It does not commit to a historical replay, start date or fixed duration. All reviewed models are precedents for analysis, not empirical validation or implementation authority.

**Review status:** Steps 1 and 2 of the approved V3.0.2 agenda are complete at an initial comparative level. The next stage is user deliberation. Detailed architecture, scheduler selection and implementation remain pending.

---

**Archive note (28 December 2026):** This is the preserved ChatGPT Library source version, retained for historical provenance and content comparison. The canonical, expanded GitHub document is `docs/architecture/V3_0_2_MULTILEVEL_MULTITIMESCALE_COMPARATIVE_REVIEW_001.md`. Do not treat this snapshot as a separate active specification or overwrite the canonical GitHub document with it.

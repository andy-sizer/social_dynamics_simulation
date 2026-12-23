# V3.0.2 — Comparative Review of Multi-Level Models and Time-Advancement Approaches

**Document ID:** V3-ARCH-REVIEW-001  
**Requirement:** V3-ARCH-TIME-001  
**Status:** Initial comparative review completed; architectural choice deliberately deferred for user deliberation  
**Target:** V3.0.2  
**Review date:** 23 December 2026  
**Scope:** Approved research steps 1 and 2 only — literature comparison and time-advancement assessment  
**Authority:** Research synthesis; not an implementation specification or mechanism approval

## 1. Executive findings

1. Multi-level agent-based modelling is an established, though methodologically diverse, field. It has precedents for explicit intermediate organisational levels, aggregation/disaggregation, demographic hierarchies, nested social groups and cross-level environmental feedback.
2. Multi-timescale modelling is also established. Existing models use monthly, annual, generational and event-based representations. There is no single convention that can be adopted without reference to the processes being represented.
3. Organisational levels and temporal scales must remain independent. A group-level process may occur rapidly; an individual life history may span decades; a population-level event may be abrupt; a cultural tradition may persist across many generations.
4. The literature provides useful components, but no reviewed source supplies a complete ready-made architecture for long-term human social evolution. The potential contribution of SDS lies in a disciplined integration, not in claiming that multi-level or multi-timescale simulation itself is novel.
5. No time-advancement strategy is selected in this review. A hybrid scheduler is a plausible candidate for further design, but that is a provisional observation, not a recommendation or decision. Fixed-step and event-driven approaches each have legitimate uses and failure modes.

## 2. Literature comparison

### 2.1 Multi-level ABM design patterns — Mathieu, Morvan and Picault (2018)

**Reference:** Philippe Mathieu, Gildas Morvan and Sébastien Picault, “Multi-level agent-based simulations: Four design patterns,” *Simulation Modelling Practice and Theory* 83 (2018), 51–64. DOI: https://doi.org/10.1016/j.simpat.2017.12.015

**Model contribution:** Provides four reusable design patterns for entities at different, coupled abstractions or organisational levels. It makes explicit the distinction between micro-to-macro aggregation and macro-to-micro disaggregation and discusses data structures and algorithms for combining patterns.

**Architectural lesson for SDS:** Cross-level relationships should be explicit, typed and directional where appropriate. Aggregates should not be treated as mysterious global variables, and higher-level structures should not automatically be assumed to be agents with the same autonomy as individuals. A design should state which level owns a state, how it is derived, and whether feedback changes lower-level behaviour.

**Limitations for SDS:** This is a general design-pattern paper, not a validated model of human social evolution and not a prescription for temporal scheduling. Its patterns must be evaluated against SDS requirements rather than adopted wholesale.

### 2.2 Review of multi-level socio-environmental ABM — Brugière, Nguyen-Ngoc and Drogoul (2022)

**Reference:** A. B. Arthur Brugière, Doanh Nguyen-Ngoc and Alexis Drogoul, “Handling multiple levels in agent-based models of complex socio-environmental systems: A comprehensive review,” *Frontiers in Applied Mathematics and Statistics* 8 (2022), 1020353. DOI: https://doi.org/10.3389/fams.2022.1020353

**Model contribution:** Reviews how multi-level concepts are represented in socio-environmental ABMs. It describes a field with multiple proposals and approaches rather than a single settled formalism.

**Architectural lesson for SDS:** Define what “level” means in each case: scale of analysis, abstraction, nested organisation, model resolution or a distinct interacting subsystem. These are not interchangeable. SDS should state why each level is represented and how it interacts with other levels. The review also supports treating multi-level design as an explicit modelling problem, not simply adding more entity classes.

**Limitations for SDS:** The review domain is socio-environmental systems, not specifically prehistoric human social evolution. The diversity of approaches means that a taxonomy is a guide to design choices, not a universal standard.

### 2.3 Intermediate levels and micro–macro coupling — Sun et al. (2026)

**Reference:** Zhanli Sun et al., “Multi-level agent-based modelling of social-ecological systems: Bridging the gap between the micro and macro levels,” *Socio-Environmental Systems Modelling* 8 (2026), article 18914. DOI: https://doi.org/10.18174/sesmo.18914

**Model contribution:** Argues that many multi-level models concentrate on micro-level interactions and macro-level aggregates while omitting important intermediate-level processes. It proposes a framework for coupling intermediate processes with micro and macro dynamics.

**Architectural lesson for SDS:** Do not jump directly from individuals to populations. Relationships, task groups, persistent groups, communities, coalitions and other intermediate structures may have their own dynamics and effects. Their status as entities, analytical views or processes must be justified separately.

**Limitations for SDS:** The paper is a social-ecological modelling framework, not empirical evidence that any particular human intermediate structure existed or operated in a specified way. SDS must not turn its suggested levels into a fixed social hierarchy.

### 2.4 Demography integrated with social simulation — Silverman et al. (2013)

**Reference:** Eric Silverman, Jakub Bijak, Jason Hilton, Viet Dung Cao and Jason Noble, “When Demography Met Social Simulation: A Tale of Two Modelling Approaches,” *Journal of Artificial Societies and Social Simulation* 16(4) (2013), 9. DOI: https://doi.org/10.18564/jasss.2327

**Model contribution:** A proof-of-concept agent-based human population model integrating behavioural mechanisms with empirical demographic elements. It analyses linked lives across individuals, households and populations and uses statistical emulation to explore parameter interactions and output uncertainty.

**Architectural lesson for SDS:** Individual life histories, household or other intermediate structures, and population-level change need to be linked without collapsing one into another. Demographic calibration, behavioural explanation and predictive claims must be distinguished. Uncertainty and parameter interaction deserve explicit treatment.

**Limitations for SDS:** Its application is modern UK partnership, health and population dynamics. Its empirical data, household assumptions and behavioural rules are not transferable as prehistoric assumptions. Its approach is a methodological precedent, not an appropriate direct model for early human social organisation.

### 2.5 Age structure and cultural-demographic feedback — Fogarty, Creanza and Feldman (2013)

**Reference:** L. Fogarty, N. Creanza and M. W. Feldman, “The role of cultural transmission in human demographic change: an age-structured model,” *Theoretical Population Biology* 88 (2013), 68–77. DOI: https://doi.org/10.1016/j.tpb.2013.06.006

**Model contribution:** An age-structured theoretical model examining how cultural traits affecting survival or fertility can change birth rates, age structure and population growth. It compares vertical, oblique and horizontal transmission.

**Architectural lesson for SDS:** Cultural and demographic processes can interact over generations; culture should not necessarily be treated as a passive output of population dynamics. Age structure and learning pathways can matter to long-run results. The model demonstrates why a single undifferentiated “generation tick” may hide important processes.

**Limitations for SDS:** The model studies specified traits with stipulated demographic effects. It does not establish that any particular cultural practice caused a historical demographic transition, and it does not provide a general social-organisation architecture.

### 2.6 ArchMatNet — Bischoff and Padilla-Iglesias (2023), with subsequent applications

**Reference:** Robert J. Bischoff and Cecilia Padilla-Iglesias, “A description and sensitivity analysis of the ArchMatNet agent-based model,” *PeerJ Computer Science* 9 (2023), e1419. DOI: https://doi.org/10.7717/peerj-cs.1419

**Model contribution:** A spatial ABM representing individuals in camps nested within bands. It includes activities such as hunting, visiting, seasonal aggregation, trading, cultural transmission and migration, and investigates how social interactions and material culture generate archaeological network proxies. Its documented time step is monthly.

**Architectural lesson for SDS:** This is a particularly relevant precedent for explicit nested social structures, spatial mobility, temporary aggregation, recurring interaction and the difference between actual social relations and archaeological traces of those relations. The model also demonstrates the importance of sensitivity analysis and repeated stochastic runs. Subsequent work finds that daily mobility, seasonal aggregation and migration can materially affect how well archaeological material networks recover social networks.

**Limitations for SDS:** It is designed to study archaeological network reconstruction, not to explain the full evolution of human society. Its camp/band structure and activity rules are modelling choices, not universal facts. Its published sensitivity work relies substantially on one-factor-at-a-time analysis, which is not the preferred experimental strategy for SDS where interactions among factors are central. Its monthly time step should not be generalised to all SDS processes.

### 2.7 Local extinction and Paleolithic cultural diversity — Premo and Kuhn (2010)

**Reference:** Luke S. Premo and Steven L. Kuhn, “Modeling Effects of Local Extinctions on Culture Change and Diversity in the Paleolithic,” *PLOS ONE* 5(12) (2010), e15582. DOI: https://doi.org/10.1371/journal.pone.0015582

**Model contribution:** A spatially explicit ABM explores how local subpopulation extinction within a persistent metapopulation affects cultural diversity, differentiation among groups and cumulative cultural change. The authors explicitly distinguish equilibrium from non-equilibrium results and discuss the effects of time averaging in archaeological assemblages.

**Architectural lesson for SDS:** Local group loss and population-level persistence are different processes. Long-run cultural patterns may be affected by demographic turnover even where individual-level transmission rules remain unchanged. The paper is a strong warning against inferring a single social or cognitive cause from a long-term archaeological pattern. It also demonstrates that simulated time and archaeological observation windows are not the same thing.

**Limitations for SDS:** It is an abstract model with deliberately restricted cultural and demographic mechanisms. Its findings are conditional on its assumptions; they do not establish the actual rate or causes of prehistoric group extinction.

### 2.8 Hybrid simulation conceptualisation — Nguyen, Howick and Megiddo (2024)

**Reference:** Le Khanh Ngan Nguyen, Susan Howick and Itamar Megiddo, “A framework for conceptualising hybrid system dynamics and agent-based simulation models,” *European Journal of Operational Research* 315(3) (2024), 1153–1166. DOI: https://doi.org/10.1016/j.ejor.2024.01.027

**Model contribution:** Offers a framework for conceptualising hybrid simulation that combines agent-based modelling, discrete-event simulation and system dynamics. It notes that practical applications are numerous but methodological guidance for combining approaches, particularly ABM and system dynamics, remains comparatively limited.

**Architectural lesson for SDS:** If multiple simulation paradigms or temporal mechanisms are combined, the conceptual model must specify why each is needed, what each represents, and how state and causality cross between them. “Hybrid” is not an excuse for loosely coupled subsystems.

**Limitations for SDS:** Hybrid simulation of methods is not identical to a hybrid time scheduler. Combining ABM with system dynamics or discrete-event simulation is a separate decision from using periodic updates and a future-event queue inside one ABM. SDS should not conflate these meanings.

### 2.9 Social-protocell hypothesis simulation — Andersson and Czárán (2023)

**Reference:** Claes Andersson and Tamás Czárán, “The transition from animal to human culture—simulating the social protocell hypothesis,” *Philosophical Transactions of the Royal Society B* 378 (2023), 20210416. DOI: https://doi.org/10.1098/rstb.2021.0416

**Model contribution:** An ABM implements a specific hypothesis about the emergence of group-level cultural inheritance through social communities, group behaviour, social learning and ecological competition. Individuals have life cycles including learning, resource acquisition, reproduction and death; traditions and communities are also represented.

**Architectural lesson for SDS:** The model is useful as an example of coupling individual life histories, community-level processes, ecology and cultural persistence. It also illustrates how a proposed group-level mechanism can be made explicit enough to simulate and challenge.

**Limitations for SDS:** The social-protocell account is a substantive and contested explanatory hypothesis, not a neutral architecture. Its group-level inheritance, selection and social mechanisms must not be imported into SDS without independent evidence review and explicit approval.

### 2.10 Neolithic expansion models — 2024–2025 examples

**References:** Examples include “Interbreeding between farmers and hunter-gatherers along the inland and Mediterranean routes of Neolithic spread in Europe” (2024), and “Modeling the European Neolithic expansion suggests predominant within-group mating and limited cultural transmission” (2025), *Nature Communications*.

**Model contribution:** These models show alternative temporal representations. One uses a generation as its time step and processes dispersal, population growth and cultural transmission in a generational sequence. The 2025 spatial ABM uses annual steps and overlapping generations, with individuals persisting across multiple years, demographic events and cultural identity change.

**Architectural lesson for SDS:** A generation-based model and an annual individual-life-history model can both address population change, but they encode different assumptions and temporal detail. Overlapping generations are a design choice that can preserve simultaneous life histories rather than forcing the entire population to reproduce or age in lockstep.

**Limitations for SDS:** These models address a specific Neolithic expansion question, with calibrated assumptions and particular genetic, mating and cultural mechanisms. They are not general templates for human social evolution. The 2025 model's annual step is not evidence that annual steps are universally appropriate.

## 3. Cross-study synthesis

### 3.1 What is established

- Explicit multi-level ABM design and cross-level coupling have a substantial methodological literature.
- Intermediate levels can be important; a simple individual/population dichotomy can omit processes that shape both.
- Demographic simulation has established approaches for linked individual, household and population dynamics, including life histories and empirical uncertainty.
- Archaeological ABMs can connect mobility, interaction, group structure and material traces, while also demonstrating that material proxies are not the social networks themselves.
- Cultural transmission, local extinction, population structure and overlapping generations can interact over long horizons.
- Both monthly, annual and generation-based time steps have been used in relevant models. These are domain-specific choices, not a consensus standard.

### 3.2 What is not established

- No single universal ontology of social levels applies to all human societies or periods.
- A camp, household, band, community, interest group and institution should not be assumed to form one nested hierarchy.
- Long-run archaeological patterns do not uniquely identify the mechanisms that produced them.
- A model's time step does not by itself establish its temporal accuracy.
- The existence of a precedent does not validate its assumptions or authorise the same mechanism in SDS.
- The reviewed studies do not provide a complete architecture integrating all the proposed SDS levels, temporal processes, evidence standards and long-run research goals.

### 3.3 Implications for SDS architecture (design questions, not decisions)

1. Distinguish entity identity from organisational level and analytical aggregation.
2. Represent relationships and intermediate social structures explicitly where justified; do not force all structures into one parent-child hierarchy.
3. Specify cross-level coupling, ownership of state, aggregation, feedback and event propagation.
4. Keep life histories, group persistence, population change, cultural persistence and environmental change as separate temporal processes.
5. Distinguish simulated events from observations and archaeological aggregation windows.
6. Preserve uncertainty, alternative hypotheses and mechanism-specific approval boundaries.
7. Treat long-run outcomes as emergent consequences to test, not historical trajectories to reproduce by default.

## 4. Comparison of time-advancement approaches

This section compares the three required approaches. It does not select one.

### 4.1 Fixed-step advancement

**Definition:** Advance the simulation clock by a fixed interval and update scheduled processes at each step. Different processes may be assigned different activation frequencies, but those schedules must be explicit and coordinated.

**Strengths:**
- Simple global clock and understandable update cycle.
- Straightforward alignment of regular environmental, demographic or observation processes.
- Easier to inspect and reproduce when update order and random-number streams are controlled.
- Useful as a transparent reference implementation for scheduler comparisons.

**Risks and costs:**
- A small step can waste computation when little changes; a large step can miss or distort events and interactions.
- Simultaneous updates create order-dependence unless state reads/writes and activation semantics are carefully specified.
- Events occurring between boundaries may be rounded, delayed or collapsed.
- A single global step can impose inappropriate activation frequencies on processes with very different rates.
- Coarse steps can create temporal aliasing, boundary artefacts and false synchrony.

**Most appropriate when:** Relevant processes evolve continuously or regularly enough for a stable resolution, and the chosen step is demonstrably fine enough for the outcomes of interest.

**SDS test obligation:** Compare at least two or more justified resolutions; examine convergence or bounded sensitivity of key outputs; test event ordering and update-order effects.

### 4.2 Event-driven advancement

**Definition:** Maintain a future-event schedule and advance the simulation clock to the next scheduled event or event time. State changes occur at event times rather than at every global interval.

**Strengths:**
- Avoids repeated updates during long inactive periods.
- Naturally represents discrete births, deaths, migrations, meetings, group changes or other events if and when such mechanisms are approved.
- Can represent irregular and widely varying event intervals precisely.
- Supports explicit event records and causal sequences.

**Risks and costs:**
- Requires robust event queues, cancellation/rescheduling, tie-breaking and same-time ordering.
- Periodic or continuously changing processes still require evaluation or approximation.
- Large numbers of scheduled events can make queue management costly.
- Event definitions can become an overly rigid ontology: not every meaningful social process is a discrete instantaneous event.
- Reproducibility is sensitive to tie-breaking, queue ordering, random-number stream use and event rescheduling.
- An event queue does not itself solve multi-level coupling or state consistency.

**Most appropriate when:** The system changes primarily at discrete, irregular events and long inactive intervals are common, with well-defined event semantics.

**SDS test obligation:** Test simultaneous events, deterministic tie-breaking, event cancellation and rescheduling, event causality, replay, and equivalence against a finer fixed-step reference where a meaningful comparison exists.

### 4.3 Hybrid time advancement

**Definition:** Combine a future-event queue with periodic or multi-rate updates. The simulation may process irregular events while also advancing scheduled processes at defined intervals.

**Strengths:**
- Can represent irregular social events and slower regular processes within one simulation clock.
- May avoid forcing every entity or process to update at every smallest interval.
- Can support regular environmental or observation windows alongside event-based life histories or interactions.
- Provides a potential bridge between detailed micro-level activity and slower processes.

**Risks and costs:**
- More complex ordering at boundaries where an event coincides with a periodic update.
- Requires precise rules for whether events happen before or after periodic updates.
- Can create hidden synchronisation assumptions and duplicated or omitted updates.
- Harder to verify than either simple approach unless the scheduler is modular and its semantics are explicit.
- “Hybrid” can mean a combined scheduler or a combination of modelling paradigms (ABM + DES + system dynamics); these must not be conflated.

**Most appropriate when:** The model demonstrably contains both irregular discrete events and periodic processes whose different activation rates matter to the science or computational feasibility.

**SDS test obligation:** Test event/periodic boundary ordering, synchronisation, deterministic replay, multi-rate interactions, and output sensitivity to alternative scheduling resolutions.

## 5. Comparative assessment

| Criterion | Fixed-step | Event-driven | Hybrid |
|---|---|---|---|
| Regular periodic processes | Strong fit | Requires scheduled recurring events | Strong fit |
| Irregular discrete events | Requires placement within steps or substeps | Strong fit | Strong fit |
| Long inactive intervals | Potentially wasteful | Efficient | Potentially efficient |
| Continuous change | Approximate at chosen resolution | Requires scheduled approximations or continuous solver | Can combine periodic approximations and events |
| Same-time ordering | Update-cycle semantics required | Queue tie-breaking required | Both boundary and queue semantics required |
| Multi-rate processes | Multiple schedules or small global step | Natural for discrete events; periodic processes still scheduled | Explicitly supported, but complex |
| Reproducibility | Relatively straightforward if ordered | Requires deterministic queue and tie-breaks | Requires both forms of control |
| Validation | Resolution/convergence tests | Event semantic and replay tests | Both sets plus cross-scheduler comparison |
| Implementation complexity | Lowest baseline | Moderate to high | Highest of the three |
| Main danger | Coarse-step artefacts and false synchrony | Event ontology and queue/order errors | Boundary ambiguity and hidden coupling |

### 5.1 Important distinction: process time, scheduler time and observation time

These are three separate concepts:

- **Process time:** The temporal semantics of the phenomenon being represented (for example, an interaction, life-history transition, group persistence or environmental process).
- **Scheduler time:** The computational mechanism that decides when model code is activated.
- **Observation time:** The intervals or windows at which model outputs are measured or aggregated.

An annual observation window does not require every process to update annually. A monthly scheduler does not mean all phenomena have monthly temporal semantics. An archaeological assemblage may aggregate activity over a long interval and should not be mistaken for a contemporaneous social network.

### 5.2 Provisional assessment, not a selection

The literature suggests that SDS should retain all three approaches as candidates until the process inventory and temporal semantics are defined. A hybrid scheduler merits detailed examination because the research programme plausibly includes irregular events, overlapping life histories, slower environmental processes and long observation windows. However, selecting it now would be premature: the actual process set, event rates, continuity assumptions and computational constraints have not yet been specified.

A fixed-step implementation should remain a candidate reference model because it may be simpler to verify and compare. Event-driven advancement may be more appropriate for particular sparse event processes. It is possible that SDS will need process-specific scheduling without needing a single global commitment to one paradigm.

No claim is made that one approach is universally more accurate or faster. Performance depends on event density, update cost, number of agents, queue overhead and the semantics of the processes.

## 6. Questions for deliberation

The following questions are deliberately left open:

1. Should SDS define a single canonical model-time axis with process-specific activation schedules, or permit explicitly coupled temporal subsystems?
2. Which processes, if any, are intrinsically continuous, periodic, event-based or mixed?
3. Should the architecture include a simple fixed-step reference scheduler even if a hybrid scheduler is later selected for production?
4. What event-ordering and simultaneity semantics should be global, and which should be defined by each process?
5. How should overlapping life histories, generations and group persistence be represented without treating a generation as a universal clock?
6. What is the minimum temporal resolution needed to preserve the phenomena SDS intends to study?
7. Which archaeological or historical observations require time-window aggregation, and how will that aggregation be distinguished from model state?
8. What evidence and performance thresholds should be required before update skipping, batching or multi-rate scheduling is accepted?

## 7. Scope and approval boundaries

This review does not:
- select fixed-step, event-driven or hybrid advancement;
- define a final organisational ontology or entity hierarchy;
- approve births, deaths, migration, reproductive strategies, gender roles, language, trade, warfare, institutions or cultural-learning mechanisms;
- commit SDS to a specific prehistoric start date, historical replay or fixed simulation duration;
- establish empirical validity for any reviewed model or its assumptions.

All reviewed models are precedents for analysis. Their scientific claims and mechanisms remain distinct from the approved SDS architecture requirement.

## 8. Sources

1. Mathieu, P., Morvan, G. and Picault, S. (2018). “Multi-level agent-based simulations: Four design patterns.” *Simulation Modelling Practice and Theory*, 83, 51–64. https://doi.org/10.1016/j.simpat.2017.12.015
2. Brugière, A. B. A., Nguyen-Ngoc, D. and Drogoul, A. (2022). “Handling multiple levels in agent-based models of complex socio-environmental systems: A comprehensive review.” *Frontiers in Applied Mathematics and Statistics*, 8, 1020353. https://doi.org/10.3389/fams.2022.1020353
3. Sun, Z. et al. (2026). “Multi-level agent-based modelling of social-ecological systems: Bridging the gap between the micro and macro levels.” *Socio-Environmental Systems Modelling*, 8, 18914. https://doi.org/10.18174/sesmo.18914
4. Silverman, E., Bijak, J., Hilton, J., Cao, V. D. and Noble, J. (2013). “When Demography Met Social Simulation: A Tale of Two Modelling Approaches.” *Journal of Artificial Societies and Social Simulation*, 16(4), 9. https://doi.org/10.18564/jasss.2327
5. Fogarty, L., Creanza, N. and Feldman, M. W. (2013). “The role of cultural transmission in human demographic change: an age-structured model.” *Theoretical Population Biology*, 88, 68–77. https://doi.org/10.1016/j.tpb.2013.06.006
6. Bischoff, R. J. and Padilla-Iglesias, C. (2023). “A description and sensitivity analysis of the ArchMatNet agent-based model.” *PeerJ Computer Science*, 9, e1419. https://doi.org/10.7717/peerj-cs.1419
7. Premo, L. S. and Kuhn, S. L. (2010). “Modeling Effects of Local Extinctions on Culture Change and Diversity in the Paleolithic.” *PLOS ONE*, 5(12), e15582. https://doi.org/10.1371/journal.pone.0015582
8. Nguyen, L. K. N., Howick, S. and Megiddo, I. (2024). “A framework for conceptualising hybrid system dynamics and agent-based simulation models.” *European Journal of Operational Research*, 315(3), 1153–1166. https://doi.org/10.1016/j.ejor.2024.01.027
9. Andersson, C. and Czárán, T. (2023). “The transition from animal to human culture—simulating the social protocell hypothesis.” *Philosophical Transactions of the Royal Society B*, 378(1872), 20210416. https://doi.org/10.1098/rstb.2021.0416
10. “Interbreeding between farmers and hunter-gatherers along the inland and Mediterranean routes of Neolithic spread in Europe” (2024). *Nature Communications*. https://doi.org/10.1038/s41467-024-51335-4
11. “Modeling the European Neolithic expansion suggests predominant within-group mating and limited cultural transmission” (2025). *Nature Communications*. https://doi.org/10.1038/s41467-025-63172-0

**Review status:** Steps 1 and 2 of the approved V3.0.2 agenda are complete at an initial comparative-review level. The next stage is user deliberation. No architecture selection or implementation is authorised by this report.

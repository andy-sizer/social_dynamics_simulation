# V3 Interest Groups and Collective Action — Research Design 001

**Document ID:** V3-RD-IGCA-001  
**Date:** 21 December 2026  
**Status:** Draft research design; no causal mechanism or institutional form is approved  
**Tracking issue:** [#47 — Design V3 interest groups and collective-action mechanisms](https://github.com/andy-sizer/social_dynamics_simulation/issues/47)  
**Baseline:** `v3.0.1`  
**Related foundations:** V3 Group Registry API Contract 001; V3 Affiliation Experiment API Contract 001; V3 group-affiliation mechanism hypotheses; V3 group and membership lifecycle rules.

## 1. Purpose

The existing V3 group foundation represents persistent social affiliation, time-bounded membership, temporary parties and interaction/association evidence. It does not yet explain how people organise around a shared stake, mobilise resources or coordinate action.

This design separates two questions:

1. **Affiliation:** with whom does an individual maintain a persistent social relationship or community membership?
2. **Organisation and collective action:** when do individuals or existing groups coordinate around a shared or overlapping interest, and what enables or prevents joint action?

The second question is the subject of this document. The term *interest group* is used as a neutral analytical label for an organised set of actors pursuing, protecting or negotiating a shared or overlapping stake. It does not imply a modern lobbying organisation, formal political association, permanent membership, a common identity, or a single internal decision system.

This document is a hypothesis and design framework. It does not authorise implementation of any particular causal mechanism.

## 2. Core conceptual distinctions

The model must keep the following entities and processes separate.

| Concept | Operational meaning | Must not be conflated with |
|---|---|---|
| Social community / persistent social group | Durable affiliation network or group identity, measured through membership and relationship continuity | A household, camp, party or organised interest group |
| Party / task group | Temporary association for a particular activity or interval | Persistent community membership |
| Household | Residential and/or resource-management unit, as separately specified | The default social or political unit |
| Interest group | Actors who organise around a shared or overlapping stake, claim, objective or problem | A community whose members are assumed to share identical interests |
| Coalition | A temporary or durable alliance among otherwise distinct actors or groups for a particular objective | A single merged community or necessarily permanent organisation |
| Collective-action episode | A bounded attempt by multiple actors to coordinate contributions or behaviour toward a joint outcome | The existence of a persistent interest group |
| Institution / rule system | Recurrent, socially recognised rules, roles or procedures that structure behaviour over time | Any one successful collective-action episode |
| Social tie / relationship | Dyadic evidence such as cooperation, trust, conflict, care, exchange or avoidance | Proof of common interest or group membership |

An interest group may include members of more than one community or household. An individual may have several overlapping stakes and affiliations. Some collective action may be organised by a durable interest group; other action may be ad hoc and involve people who do not share persistent group membership. Conversely, a group may exist without ever successfully coordinating collective action.

A shared objective must not be assumed to imply identical preferences about methods, costs, timing or distribution of benefits.

## 3. Questions the model should explain

The research programme should investigate:

- How do actors recognise a shared problem, opportunity, threat or stake?
- When do common interests become sufficiently salient to motivate organisation?
- How do individuals decide whether to participate, abstain, contribute, defect, exit or oppose an action?
- How do actors communicate, coordinate timing and allocate tasks?
- How do trust, reputation, reciprocity, norms, identity and prior relationships affect participation?
- When do leaders, brokers, organisers or delegates emerge, and when is coordination decentralised?
- How are decisions made where preferences conflict?
- How are contributions, costs, risks and benefits distributed?
- Under what conditions does collective action succeed, fail, persist, recur or dissolve?
- Can a successful organisation survive membership turnover or leadership change?
- When does repeated coordination become an institution or create durable asymmetries in influence?

The last question is a bridge to later institutional and power modelling. It should not be answered by assuming that organisation inevitably creates hierarchy.

## 4. Candidate explanatory mechanisms

Treat these as competing or interacting hypotheses. They are not a checklist of mechanisms that must all be implemented.

### H0 — Explicit organisation and action baseline

Interest-group membership, objectives and collective-action episodes are supplied as scenario inputs. No endogenous formation or mobilisation is inferred.

Purpose: a neutral representation and control condition. It allows the model to test consequences of organisation without claiming to explain its origin.

### H1 — Shared exposure or interdependent stakes

Actors are more likely to organise when they experience a common problem, opportunity, risk or dependence on a shared outcome.

Candidate inputs: exposure, dependence, expected benefit, expected loss, perceived commonality and timing.

Caution: objectively similar exposure need not be perceived as shared; actors may disagree about causes, priorities or remedies.

### H2 — Expected benefits, costs and participation thresholds

Participation depends partly on expected individual and collective benefits, contribution costs, risk, uncertainty and the expected participation of others.

Candidate inputs: actor-specific stakes, action cost, expected benefit, probability of success, group size and perceived participation.

Caution: do not assume fully informed calculation or reduce all motives to material payoff. Heterogeneous preferences and bounded information matter.

### H3 — Reciprocity, trust and reputation

Repeated interaction and expectations of future relations may support contributions, reduce uncertainty and make defection consequential.

Candidate inputs: prior cooperation, reciprocal exchange, reputation evidence, network position and expectations of future interaction.

Caution: existing social ties may facilitate collective action but are neither necessary nor sufficient; avoid circularly using group membership as proof of trust.

### H4 — Norms, identity and shared commitment

Shared expectations, moral commitments or a sense of collective identity may motivate participation beyond immediate material returns.

Candidate inputs: norm endorsement, perceived obligation, identity salience, public commitment and perceived legitimacy.

Caution: do not equate identity with unanimity, or assume that identity automatically produces cooperation. Norms may be contested and identities multiple or situational.

### H5 — Selective incentives and differentiated benefits

Participation may be encouraged by benefits that accrue selectively to contributors or members, or discouraged by exclusion from benefits.

Candidate inputs: member-only benefits, status, access, reciprocal services, contribution-linked rewards and opportunity costs.

Caution: distinguish selective incentives from coercion and from the collective good itself. Do not assume all benefits can be privately allocated.

### H6 — Leadership, brokerage and delegated coordination

Some actors may coordinate, communicate, represent, mediate or organise collective action. Their influence may arise from knowledge, skill, social connections, resources, reputation or situational need.

Candidate inputs: expertise, communication reach, network brokerage, prior success, legitimacy, resource capacity and accountability.

Caution: leadership is a possible solution to coordination problems, not a universal requirement. Avoid assigning permanent leaders or authority by default. Distinguish influence, coordination roles and coercive power.

### H7 — Rules, monitoring and graduated responses

Groups may develop explicit or implicit rules for contributions, decision-making, access, monitoring, dispute resolution and responses to non-participation.

Candidate inputs: rule clarity, monitoring capacity, legitimacy, detection probability, response proportionality and appeal/exit options.

Caution: rules may be absent, informal, contested, selectively applied or ineffective. Do not assume central enforcement or a state-like authority.

### H8 — Network structure and coalition formation

Existing relationships and overlapping affiliations may shape mobilisation, information flow, coalition formation and coordination costs.

Candidate inputs: network density, bridges, homophily, cross-cutting ties, group overlap, communication paths and brokerage.

Caution: network connectivity is not equivalent to agreement. Cross-cutting ties may support cooperation or create conflicting obligations.

## 5. Collective-action episode: proposed process decomposition

A future model should represent the following as analytically distinct stages, even if a minimal implementation combines some of them:

1. **Issue or opportunity:** a problem, shared resource, public good, threat, opportunity or claim becomes relevant.
2. **Recognition and framing:** actors identify the stake and interpret who is affected, what is at issue and what action might help.
3. **Mobilisation:** communication, invitation, persuasion, commitment or other processes recruit participants.
4. **Decision and coordination:** participants agree, negotiate or fail to agree on objectives, roles, timing and procedures.
5. **Commitment and contribution:** actors make commitments and contribute labour, time, knowledge, material resources, risk-bearing or other effort.
6. **Execution:** coordinated behaviour is attempted.
7. **Outcome:** the action succeeds, partly succeeds, fails, is interrupted or produces unintended consequences.
8. **Distribution:** benefits, costs, risks and losses are distributed among participants, non-participants and affected outsiders.
9. **Learning and continuation:** actors update expectations, relationships, reputations and rules; the organisation may persist, change, split, merge or dissolve.

A collective-action episode must be recordable even when it fails before execution. A failed attempt is analytically informative and must not disappear from the event history.

## 6. Data and API boundaries to preserve

The existing group registry should remain the source for persistent social-group and party membership records. It should not be overloaded to represent interest-group organisation.

Before implementation, decide whether interest groups require a distinct entity and membership ledger. The likely conceptual separation is:

- `InterestGroup`: an organised actor with an identity and lifecycle.
- `InterestGroupMembership`: a time-bounded relation between an actor (individual or, if justified, another organisation) and an interest group.
- `Interest` or `Claim`: a typed stake/objective with provenance and actor-specific salience or position.
- `CollectiveActionEpisode`: a bounded attempt with issue, objective, status and timing.
- `Participation`: an actor's role and time-bounded involvement in an episode.
- `Contribution`: a typed record of effort, resource, knowledge, risk or other input; do not presume all contributions are commensurable.
- `CoordinationEvent`: proposals, commitments, decisions, task assignment, execution and completion/failure events.
- `OutcomeAndDistribution`: outcome and actor-level benefits/costs, including effects on non-participants where measurable.

These are candidate concepts, not approved schemas. In particular, the design must not create a new resource pool or accounting system before checking the existing resource and household accounting boundaries.

Keep the following separate:
- objective conditions versus actors' beliefs about those conditions;
- stated interests versus inferred interests;
- willingness to participate versus actual participation;
- promised contributions versus delivered contributions;
- formal rules versus observed behaviour;
- leadership/coordination versus authority/enforcement;
- action outcome versus distributional consequences.

All time-bounded records should use the repository's agreed temporal conventions once the API design is approved. Every public interface will require an API-01 contract and automated tests.

## 7. Scientific diagnostics

Candidate measures include:

**Organisation**
- group formation, persistence, entry/exit and membership turnover;
- number and overlap of memberships;
- diversity of interests and positions within a group;
- group survival independent of identifier persistence.

**Mobilisation and participation**
- invitation and recruitment rates;
- participation probability conditional on opportunity and exposure;
- participation concentration and representativeness;
- abstention, refusal, exit and opposition;
- participation by network position and prior relationship.

**Contribution and coordination**
- commitments versus realised contributions;
- contribution heterogeneity and concentration;
- coordination delay, task completion and communication reach;
- monitoring and dispute-resolution activity;
- free-riding indicators, carefully distinguished from inability, exclusion or disagreement.

**Outcomes and distribution**
- action success, partial success, failure and unintended outcomes;
- total costs, risks and benefits by actor where measurable;
- distribution of gains and losses among participants, non-participants and outsiders;
- whether repeated success changes future capacity, access or influence.

**Long-run change**
- recurrence of collective action;
- organisational continuity across membership turnover;
- emergence, persistence or disappearance of rules and roles;
- changes in inequality, resource access and bargaining position, treated as outcomes rather than built-in assumptions.

Report uncertainty and sensitivity to observation coverage, missing events, time resolution and measurement choices. Do not treat an unobserved contribution as a zero contribution.

## 8. Synthetic scenarios and counterexamples

Before selecting a mechanism, construct deterministic scenarios with expected outcomes stated in advance:

1. **Shared stake, low trust:** actors face a common problem but have weak prior relationships.
2. **Strong ties, divergent stakes:** close associates disagree about the objective or distribution of costs.
3. **Cross-community coalition:** participants from different persistent communities organise around one issue without merging their communities.
4. **Ad hoc collective action:** actors coordinate once without creating a persistent interest group.
5. **Persistent group, no action:** an interest group remains organised but fails to mobilise.
6. **Free-riding opportunity:** some actors can benefit without contributing; compare alternative participation mechanisms.
7. **Unequal capacity:** actors have different time, knowledge, resources or risk tolerance; test whether participation becomes skewed.
8. **Leadership without hierarchy:** a coordinator emerges for one task and then relinquishes the role.
9. **Leadership capture:** a coordinator attempts to retain control; test alternative accountability and exit arrangements without assuming capture always succeeds.
10. **Rule conflict:** members disagree about a rule or its application; record dispute and possible resolution, exit or breakdown.
11. **Successful action, unequal distribution:** the joint objective is achieved but benefits and costs are unevenly distributed.
12. **Failure and recovery:** an unsuccessful attempt changes trust, expectations and the probability of future action.

These scenarios test whether the representation can express different outcomes. Passing them is not evidence that a mechanism is empirically true.

## 9. Experimental strategy

Use a staged comparison:

1. Establish H0 explicit-organisation and explicit-action scenarios.
2. Screen a small set of candidate mechanisms independently to verify implementation and expected direction of effects.
3. Select plausible mechanisms for factorial or fractional-factorial experiments that estimate interactions, consistent with EXP-01.
4. Include actor heterogeneity, group size, network structure, expected benefit, contribution cost, uncertainty and repeated interaction as candidate interacting factors.
5. Test ecological conditions jointly where relevant, including resource abundance, predictability, heterogeneity/concentration, monopolizability and mobility (EXP-02).
6. Run counterfactual ablations (for example, remove reputation while holding other conditions constant) and robustness tests across observation windows and thresholds.
7. Compare qualitative outcomes and distributions, not only average cooperation or total output.

Do not use one-factor-at-a-time results as the main basis for causal conclusions. Avoid tuning parameters solely to produce hierarchy, inequality or successful collective action.

### 9.1 Group emergence, environmental harshness and longer horizons (proposed research extension)

The explicit-input H0 scenarios do not test endogenous group formation. Their supplied groups and episodes are fixtures, not outcomes generated by the model. In particular, a scenario titled “persistent group, no action” or “cross-community coalition” demonstrates representational capacity only; it does not show that the specified circumstances would cause a group to form.

Before interpreting a failure to observe groups, distinguish three possibilities:

1. **No formation opportunity:** the simulated conditions never create a shared/interdependent stake or a sufficiently valuable collective objective.
2. **Insufficient incentive or capacity:** a potential group would be useful, but expected benefits do not exceed participation, coordination, exposure or enforcement risks, or actors lack the resources/communication capacity to organise.
3. **Missing or suppressive mechanism:** the model does create objectively favourable conditions, but has no process that recognises shared stakes, communicates them, recruits participants, creates commitments or establishes a persistent organisation; alternatively, another model rule may unintentionally prevent those transitions.

Do not infer (3) from H0, because H0 has no formation process by design. In a later endogenous model, instrument each stage so that the first missing transition can be identified.

For an emergence test, define an *opportunity condition* independently of the outcome. For example, calculate from scenario inputs the expected joint benefit of a specified collective response, its actor-specific costs and risks, the distribution of those costs/benefits, and the feasible alternatives available to actors. Keep objective conditions separate from agents' beliefs and information. Pre-register what counts as formation (minimum membership, persistence duration, and whether a group must take action) and what counts as successful persistence. A group should not be counted as having emerged merely because a collective-action episode occurred.

Use matched environmental treatments rather than simply making every scenario harsher:

- **Baseline:** ordinary resource availability and variability.
- **Shared external pressure:** a common threat or environmental shock that makes coordination potentially valuable to several actors.
- **Unequal exposure:** the same aggregate shock, but with different actor-level impacts.
- **High volatility / unpredictability:** lower reliability of future resources without necessarily lowering the long-run mean.
- **Severe scarcity:** lower mean availability, which may reduce the surplus available for cooperation as well as increase the value of pooling or coordination.
- **Concentrated / monopolizable resources:** test whether scarcity creates incentives for coalition, exclusion, control or conflict rather than assuming cooperation.
- **Recovery:** restore conditions after a shock to test whether groups persist, dissolve or change purpose.

“Harshness” is not a one-directional cooperation parameter. Shared danger and interdependence can increase the value of coordination; extreme scarcity can reduce spare capacity, raise the cost of contributions, intensify competition and undermine trust. The model should therefore vary severity, predictability, distribution and commonality separately, then test interactions. Preserve the approved multifactorial/factorial approach rather than relying on one-factor-at-a-time conclusions.

Longer runs are warranted once the relevant endogenous mechanisms exist. First establish short-run transition tests, then run matched replications over progressively longer horizons (for example, 100, 500 and 1,000 model ticks, subject to the model's calibrated time unit). Report independent random seeds, uncertainty intervals, group formation and dissolution rates, membership turnover, time-to-first-formation, persistence, collective-action frequency, outcomes and distribution. Include burn-in and transient diagnostics where appropriate. Longer duration alone does not repair a missing mechanism and can amplify unintended feedbacks; inspect trajectories and mechanism-level event logs, not only end-state averages.

A useful falsification test is a deliberately favourable opportunity treatment in which the specified joint benefit is materially greater than individual alternatives and coordination costs are bounded. If no group or coalition forms, inspect whether the model has any route from shared exposure to recognition, communication, recruitment and organisation. A second counterfactual should remove one of those routes at a time. Conversely, if groups form under neutral or adverse conditions without an explanatory pathway, that suggests an unintended default or a threshold/initialisation artefact.

This extension is a proposed research protocol only. It does not approve a formation mechanism, a harshness parameter, a group-formation threshold, or a particular time horizon.

## 10. Evidence base and cautions

The initial literature suggests several complementary approaches rather than one universal theory:

- Glowacki and Lew-Levy review norms, reciprocal exchange, reputation, relational wealth and risk-buffering institutions as mechanisms supporting cooperation in small-scale societies. This is useful for avoiding a narrow material-incentive-only model. (2022, *Current Opinion in Psychology*, 44:44–48, https://doi.org/10.1016/j.copsyc.2021.08.026; PMID 34562700.)
- Boyd and Richerson review evidence for large-scale collective action in small-scale foraging societies, including communal hunts, shared facilities, environmental investment, alliances and trading networks. This cautions against assuming that large-scale collective action is exclusively a feature of recent states. (2022, *Evolutionary Anthropology*, 31:175–198, https://doi.org/10.1002/EVAN.21944.)
- Olson's classic analysis foregrounds free-riding, group size and selective incentives, but subsequent work shows that this is not a complete account of collective action. Treat it as one family of hypotheses, not a universal law. (Olson, 1965, *The Logic of Collective Action*; see also the Stanford Encyclopedia of Philosophy overview, https://plato.stanford.edu/entries/free-rider/.)
- Ostrom's work and later collective-action research emphasise the role of local rules, relationships, monitoring, trust and context, including decentralised solutions. The model should compare institutional arrangements rather than assume that either central authority or private ownership is necessary. (Ostrom, 2009, “Collective Action Theory,” *Oxford Handbook of Comparative Politics*, https://doi.org/10.1093/oxfordhb/9780199566020.003.0008.)
- Polletta and Jasper's review of collective identity cautions against reducing mobilisation to structurally given interests or selective incentives alone. (2001, *Annual Review of Sociology*, 27:283–305, https://doi.org/10.1146/annurev.soc.27.1.283.)
- von Rueden and van Vugt review leadership in small-scale societies, highlighting varied roles and contexts rather than a universal formal hierarchy. (2015, *The Leadership Quarterly*, 26(6):978–990, https://doi.org/10.1016/j.leaqua.2015.10.004.)

These sources are an initial orientation, not a systematic review. A later evidence register should identify comparative cases, measurement quality, disagreements, boundary conditions and evidence gaps before parameter calibration.

## 11. Explicit exclusions for the first design increment

Do not assume or implement at this stage:

- that every individual belongs to an interest group;
- that all members of a group have identical interests or preferences;
- that group membership is permanent or exclusive;
- that collective action requires a permanent organisation;
- that a leader, chief, council, vote or formal hierarchy is always present;
- that coordination implies coercion;
- that non-participation is necessarily free-riding;
- that every collective benefit is a material resource;
- that collective action necessarily succeeds;
- that successful organisation inevitably produces inequality, domination, class, caste or slavery;
- that the existence of rules implies a state or central authority.

Institutionalisation, durable political power, inter-group coercion/conflict and the emergence of stratification should be specified as later research modules with their own hypotheses and tests.

## 11.1 Future research question: reproductive strategies and group emergence

**Status: recorded for possible later investigation only. Not approved for implementation.**

A further hypothesis has been raised for the research roadmap: reproductive strategies may materially influence the emergence, composition, persistence and boundaries of social groups. Investigating this may require modelling sex- and gender-related dimensions, but these concepts must not be collapsed into a single variable or assumed to have universal effects.

If this topic is revisited, the research should first distinguish:
- biological reproductive roles and constraints relevant to the population being modelled;
- mating and pair-bonding systems, parental investment and caregiving arrangements;
- social gender categories, identities, roles and culturally variable expectations, where supported by the evidence and relevant to the model;
- kinship, descent, residence, inheritance and resource-transfer rules;
- reproductive timing, fertility, birth spacing, offspring dependency, mortality and demographic structure;
- variation within populations and across ecological and historical contexts.

The model should not assume a binary or fixed set of social gender roles as a universal rule, nor infer social behaviour directly from reproductive biology. Candidate mechanisms should be grounded in comparative evidence and framed as testable alternatives. They may affect cooperation, coalition formation, household composition, mobility, intergenerational support, conflict, care and access to resources through different pathways.

A future study should ask whether reproductive and caregiving constraints change the relative benefits, costs and risks of group membership, and whether these effects interact with ecology, demography, kinship, residence patterns and resource distribution. It should also test counterexamples in which similar reproductive conditions produce different social arrangements.

For now, this is a research question to retain for a later roadmap review. It does not change the H0 implementation, approve gender or reproductive variables, or authorise a behavioural mechanism.

## 12. Decisions required before API design or implementation

1. Is an interest group always a persistent organisation, or can the same construct represent short-lived organised groups? If both, which lifecycle states distinguish them?
2. Can an interest group include organisations as members, or only individuals in the first version?
3. Are interests represented as declared claims, inferred stakes, preferences, or separate fields for all three?
4. Can an actor belong to groups with conflicting interests, and how are conflicting commitments represented?
5. What is the minimum definition of a collective-action episode, including failed attempts?
6. Which contribution types are required initially, and which are explicitly out of scope?
7. Should the first executable slice be an event ledger with explicit inputs (H0), or should one replaceable participation policy be included?
8. Which comparative cases and empirical observations will be used to assess the candidate mechanisms?

## 13. Recommended next step

Review this document's entity boundaries and hypotheses first. Then prepare a focused glossary and a minimal event/data contract for an explicit-input collective-action episode (H0). Only after that representation is tested should one or more endogenous participation or coordination mechanisms be selected for separate user approval.

No scientific mechanism is accepted by this document. The purpose is to create a framework in which rival explanations can be compared without baking the desired result into the model.

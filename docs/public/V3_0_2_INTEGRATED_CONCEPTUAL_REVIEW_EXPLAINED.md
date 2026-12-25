# Understanding the Social Dynamics Simulation: an integrated conceptual review

**Date:** 23 December 2026  
**Status:** Research explanation. This is not an approved software design or a commitment to implement every topic.

## What this review is trying to do

The Social Dynamics Simulation is intended to explore how social arrangements change over time. Before deciding how to programme those changes, we need a clear picture of the kinds of things involved, how they affect one another, how quickly they change, and what the model should calculate versus allow to emerge.

The review completed five phases.

## 1. What kinds of things might the simulation represent?

Candidate concepts include individuals, households, relationships, groups, populations, places, resources, knowledge and technologies, rules and institutions, and events such as migration or disasters.

They are not interchangeable. A household is not necessarily a kinship group. A group is not the same as a population. Living in the same place does not automatically make people a group. Membership does not necessarily mean participation, influence or personal identification. People can cooperate, exchange, care for or compete with people outside their household or group.

These are conceptual categories, not a final list of software objects.

## 2. What processes might change them?

The research groups possible processes into population and life-course changes; interaction and learning; material production and exchange; collective organisation; cultural and institutional change; and environmental or disruptive events.

Conditions such as scarcity, resource concentration, mobility, connectivity and danger are not mechanisms in themselves. Scarcity, for example, does not automatically produce either cooperation or conflict. The effects depend on relationships, rules, power, alternatives and previous circumstances.

## 3. How can changes feed back across levels?

An individual's actions may contribute to a group arrangement. That arrangement may then change the individual's opportunities and obligations. Those changed circumstances can affect later actions.

Likewise, migration or a population shock can alter household composition, relationships, resource access and the continuity of knowledge or institutions. Effects can travel upward, downward and sideways between people, households, groups and populations.

The review distinguishes **aggregation** from **emergence**. Aggregation calculates a summary, such as a population total. Emergence concerns a pattern produced through interactions that may then influence what happens next. A group-level arrangement that changes individual behaviour is more than just a statistic.

## 4. How should time be handled?

Different processes can run at different speeds. A conversation may take a short time; caregiving and learning may unfold over longer periods; population and institutional changes may take generations. Sudden shocks can interrupt slower processes.

Three kinds of time need to be kept separate:

- **Process time:** how the social process unfolds.
- **Scheduler time:** how the computer advances and orders model updates.
- **Observation time:** when the model records or reports what happened.

The project is still comparing fixed-step, event-driven and hybrid scheduling. This review does not select a winner. A scheduler must be judged on whether it represents the same intended processes correctly, not simply on whether it appears faster.

## 5. What should be specified, and what should emerge?

The review proposes five useful categories:

- **Scenario inputs:** starting populations, locations, resources, environmental conditions or externally imposed rules.
- **Endogenous mechanisms:** processes the model represents as operating during a simulation, such as learning or exchange.
- **Emergent properties:** patterns that arise from interactions, potentially including group organisation or persistent conventions.
- **Derived outputs:** measurements such as group sizes, resource concentration or inequality indices.
- **Uncertain questions:** historical or scientific explanations where evidence is incomplete or competing interpretations remain possible.

A model should not describe a pattern as emergent if it has simply inserted that pattern as an input. Nor should an uncertain historical explanation be turned into a certain mechanism without justification.

## Overall conclusion

The research points towards a model of interacting people, relationships, households, groups, populations, environments and institutions, with feedback across levels and different temporal processes. It does not point towards one inevitable ladder from small groups to hierarchy or states.

This is a conceptual foundation for later decisions. It does not approve a final ontology, scheduler, social mechanism or implementation. Each mechanism will still need a clear explanation, evidence, assumptions and a way to test whether it behaves as intended.

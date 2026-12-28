# Social Dynamics Simulation — Comparative Sociality and Group Boundaries Addendum

**Date:** 21 December 2026  
**Status:** Design addendum for discussion; not an approved implementation specification.  
**Related document:** `GROUP_MODEL_DESIGN_PROPOSAL_2026-12-21.md`

## 1. Purpose

Comparative primatology provides a useful way to sharpen the operational definition of a social group. The key lesson is that a social group should not be equated with a set of individuals who are physically co-present, biologically related, resident in one household, or engaged in the same activity at every moment.

A useful working definition for this project is:

> A social group is a relatively persistent set of individuals whose repeated social associations, interactions and/or coordinated activities create a recognisable pattern of affiliation that distinguishes it from incidental co-location or temporary gatherings.

This is an operational modelling definition, not a claim that all species or human societies have one universally agreed group boundary. Evidence and thresholds will vary by social system and research question.

## 2. Separate four dimensions of social systems

Keep these concepts analytically distinct:

1. **Social organisation:** composition and size of social units, including sex composition and whether units are stable or fluid.
2. **Social structure:** the pattern and quality of relationships and interactions among individuals (e.g. affiliation, grooming, cooperation, aggression, dominance, coalition and avoidance).
3. **Mating/reproductive system:** who reproduces with whom and the distribution/timing of reproduction. Do not infer this from group composition or partnership labels.
4. **Care system:** who provides care, protection, provisioning and other support to offspring or dependants.

These dimensions can influence one another, but should not be collapsed into one field or one assumed social type.

## 3. Comparative examples as design tests

- **Gorilla-like cohesive units:** a relatively stable set of individuals often travels, feeds and rests together. Co-presence and shared ranging are useful evidence, but membership still needs to be tracked over time.
- **Chimpanzee-like fission–fusion communities:** a persistent community contains individuals who may be distributed among temporary parties. Party membership changes without necessarily changing community membership. Community-level continuity must therefore be represented separately from momentary co-presence.
- **Orangutan-like dispersed/semi-solitary systems:** adults may forage and travel largely alone while retaining maternal bonds, overlapping ranges, neighbour relations or occasional associations. Do not force all individuals into cohesive groups merely because the model requires a group entity. The model must permit weak, sparse or dyadic social structures and, where appropriate, no active group membership.

These are comparative patterns, not rigid species templates. There is variation within species and populations; the model should represent dimensions and mechanisms rather than hard-code species stereotypes.

## 4. Proposed hierarchy of association

Represent different temporal and social scales separately:

- **Social network/community:** persistent pattern of affiliation and interaction among individuals over a longer observation window.
- **Subgroup/party:** temporary association of individuals within or across a community, with its own start/end times and membership.
- **Encounter:** time- and place-bounded interaction among individuals, whether members of the same or different communities.
- **Household/residential unit:** domestic or residential association, maintained separately from social affiliation.
- **Kinship network:** biological and social parentage/kin ties, which may cross all the above boundaries.

An individual may be affiliated with a community while absent from its current party; may join a temporary party without changing community; and may encounter outsiders without becoming a member of their group.

## 5. Operational evidence for group affiliation

Do not define group membership by a single criterion such as shared location or kinship. Candidate evidence includes:

- repeated association across multiple observation periods;
- frequency and duration of co-presence, adjusted for opportunities to encounter;
- repeated affiliative or cooperative interactions;
- stable or recurrent interaction-network ties;
- coordinated activities or collective action;
- shared range use or territorial behaviour, where relevant;
- recognition, tolerance, preferential treatment or differentiated responses toward insiders and outsiders, where the model has a defensible mechanism for these behaviours.

Not every group needs every feature. Their relative importance should be treated as hypotheses or system-specific operational rules. Shared range alone is insufficient: neighbouring populations may overlap without constituting one social group. Kinship is neither necessary nor sufficient.

For a computational model, membership can initially be explicit and event-based, while diagnostics calculate whether observed association patterns support the assumed group boundaries. A later, more ambitious model could infer communities from a weighted temporal social network. Do not make a complex network-detection algorithm a prerequisite for the first implementation.

## 6. Implications for software design

Add a distinct temporary-association entity, provisionally `Party` or `Subgroup`, rather than overloading `SocialGroup`:

- `SocialGroup` (or `Community`): persistent affiliation identity and lineage;
- `GroupMembership`: time-bounded affiliation of an individual with a social group;
- `Party` / `Subgroup`: temporary gathering with start/end times;
- `PartyMembership`: time-bounded participation in a party;
- `Encounter`: optional event linking participants, time, place and interaction type;
- `SocialTie` / `InteractionEvent`: time-aware relationship evidence, with direction, type, frequency/intensity where justified, and provenance.

The initial model can use explicit group membership and simple temporary parties. It should not infer that party departure is group departure. Nor should a temporary encounter create membership automatically.

Potential derived diagnostics include:

- group-level membership persistence and turnover;
- party size, duration and composition distributions;
- frequency of party switching;
- proportion of time individuals spend alone, with party members, or with outsiders;
- network density, tie persistence and association strength;
- alignment or divergence between social affiliation, kinship, household and location;
- rates of within-group versus between-group interaction;
- structural continuity of a community despite changing party composition.

## 7. Ecological and social trade-offs

Comparative examples suggest that grouping patterns can reflect trade-offs between benefits and costs, including:

- predation risk and collective defence;
- food abundance, patchiness, predictability and spatial dispersion;
- feeding competition and travel costs;
- access to mates and reproductive competition;
- infant care, protection and alloparental assistance;
- disease transmission and other density-dependent costs;
- territorial defence, neighbour relations and intergroup competition.

These should be independent candidate mechanisms or environmental variables. Do not encode a simplistic rule such as “scarce food causes solitary behaviour” or “abundant food causes groups”. The effects can differ by sex, age, reproductive state, ecology, social bonds and species/population context. Factorial experiments should examine interactions.

## 8. Recommended design consequences

1. Refine the project's working definition of a social group around persistent social affiliation, not mere co-location.
2. Distinguish persistent communities from temporary parties and encounters.
3. Keep social organisation, social structure, mating/reproductive system and care system separate.
4. Permit solitary, dyadic, weakly associated, cohesive and fission–fusion patterns within one general architecture.
5. Keep kinship, household, location and social membership independent.
6. Treat group boundaries as operational hypotheses that can be measured and tested, not as self-evident facts.
7. Begin with explicit membership and simple party records; add network-based inference only when the simpler implementation is validated.
8. Use comparative primate systems as test cases for model flexibility, not as direct templates for human social evolution.

## 9. Research references for the design discussion

- Lindenfors, P. (2018), “Primate Social Evolution,” *The International Encyclopedia of Anthropology*. Discusses sociality, social-unit composition, fission–fusion and social networks.
- Koops et al. (2024), “Flexible grouping patterns in a western and eastern chimpanzee community,” *American Journal of Primatology*, 86(4), e23593. https://doi.org/10.1002/ajp.23593. Documents flexible party composition and cautions against broad generalisations from limited populations.
- “Primate social organization evolved from a flexible pair-living ancestor” (2023), *Proceedings of the National Academy of Sciences*. Separates social organisation, social structure, mating system and care system. https://pmc.ncbi.nlm.nih.gov/articles/PMC10769843/
- “Evolution of Multilevel Social Systems in Nonhuman Primates and Humans” (2012), *International Journal of Primatology*. Discusses fission–fusion dynamics and multilevel social organisation. https://link.springer.com/article/10.1007/s10764-012-9618-z

## 10. Status

This addendum records a conceptual refinement prompted by comparative primate examples. It supplements, but does not replace, the group model design proposal. It is not an approved implementation specification and does not authorise changes to V2.0.7. The proposed distinction between persistent social groups and temporary parties should be considered during V3 design review.
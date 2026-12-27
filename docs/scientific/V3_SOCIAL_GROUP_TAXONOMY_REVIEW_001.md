# V3 Social Group Taxonomy Review 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-GROUP-TAX-001  
**Version:** 0.1  
**Status:** RESEARCH REVIEW — proposed analytical framework; taxonomy and operational rules not approved  
**Date:** 27 December 2026  
**Purpose:** Literature-informed review supporting SCI-05; not an implementation specification.

## Executive findings

The literature supports the owner's proposed distinction between formally defined analytical group types that can be instantiated in an initial scenario and the same kinds of entities being formed or recognised during a run. It also supports treating kinship, family, household, residence, activity and wider social affiliation as analytically distinct dimensions that may overlap.

A single flat taxonomy is not advisable. These terms refer to different principles of social organisation: relatedness, descent, domestic organisation, co-residence, coordinated activity, corporate membership and wider identity/affiliation. A person may simultaneously participate in several such formations. Some are bounded groups with explicit membership; others, especially ego-centred kindreds and broad identity categories, may be better represented as networks or classifications rather than as a single corporate group.

Proximity, shared characteristics or a one-off gathering do not by themselves establish a social group. Recognition should depend on the defining relation or organising principle for the proposed type, supported by explicit evidence and a declared recognition rule.

## 1. Evidence base and scope

This is a first-pass scoping review, not a systematic review or exhaustive cross-cultural catalogue. It draws on anthropological teaching and reference material, Human Relations Area Files (HRAF), archaeological household scholarship and peer-reviewed research on contemporary hunter-gatherer social organisation. These sources help define distinctions and identify empirical variation; they do not justify universal group types, universal prevalence or a single evolutionary sequence.

Key sources:
- OpenStax, [Defining Family and Household](https://openstax.org/books/introduction-anthropology/pages/11-2-defining-family-and-household).
- HRAF, [Residence and Kinship](https://hraf.yale.edu/ehc/summaries/residence-and-kinship).
- Cambridge University Press, Martine Segalen, [Kinship and Kinship Groups](https://www.cambridge.org/core/books/abs/historical-anthropology-of-the-family/kinship-and-kinship-groups/9B14AA31496D3826DB77D56276C9471B).
- Robert Parkin, [Kinship, Oxford Bibliographies in Anthropology](https://academic.oup.com/reference/62334/reference-article-abstract/554048140).
- Bird et al. (2019), [Variability in the organization and size of hunter-gatherer groups](https://doi.org/10.1016/j.jhevol.2019.03.005).
- OpenStax, [Gathering and Hunting](https://openstax.org/books/introduction-anthropology/pages/7-3-gathering-and-hunting).
- Stella G. Souvatzi, [A Social Archaeology of Households in Neolithic Greece](https://www.cambridge.org/core/books/social-archaeology-of-households-in-neolithic-greece/).
- [Lineal kinship organization in cross-specific perspective](https://pmc.ncbi.nlm.nih.gov/articles/PMC6664128/).

## 2. Core analytical distinctions

### 2.1 Relatedness is not the same as group membership

Kinship is culturally reckoned and socially consequential; it is not reducible to biological relatedness alone. Consanguineal, affinal, adoptive, classificatory and other socially recognised relations may matter differently across societies. Descent rules select and organise some relationships into more bounded groups, but not every set of relatives is a corporate descent group.

An ego-centred kindred is important for the model: each person's network of recognised relatives may differ. It is not necessarily one shared, bounded group with identical membership for every participant. Lineages and clans, by contrast, may be treated as descent-based social units where membership is recognised through a specified descent principle or claimed common ancestry. Terminology and boundaries vary and must be operationalised for each scenario.

### 2.2 Family is not synonymous with household

A family is commonly organised through kinship and social alliance and may involve care, reproduction and obligations. It need not live in one residence. A household is better approached as a domestic/residential and often economic arrangement: people may share residence, provisioning, production, consumption or care without all being relatives. Conversely, relatives may live across multiple households or locations.

Archaeological household research reinforces that a household is not merely a building or a list of co-residents; it can be analysed through actors, tasks, roles, relationships, material practices, spatiality and change through time. The simulation should avoid defining household solely by shared coordinates or a dwelling identifier.

### 2.3 Residence is not the same as social community

Camps, settlements and residential groups are spatially situated formations, but residential composition can be fluid. Research on hunter-gatherers distinguishes residential groups from foraging/activity groups and warns against assuming small residential units are nested inside small, bounded communities. Membership and interaction networks can extend beyond the current camp.

### 2.4 Activity groups are not necessarily residential groups

A party assembled for hunting, gathering, travel, defence, ritual, exchange or another task can have a different membership from the residential group. Such groups may be temporary, recurrent or persistent. Their membership should be recorded as participation in a defined activity or coordination unit, not inferred from residence or kinship.

### 2.5 Social groups require a recognised organising relation

A crowd, co-located population, demographic category or set of people sharing one attribute is not automatically a social group. Relevant organising relations may include sustained interaction, shared activity, mutual obligations, common rules, collective identity, recognised membership or coordinated action. Different group types need not require all these features; criteria should be type-specific rather than collapsed into one universal threshold.

## 3. Candidate analytical domains (not a final taxonomy)

The evidence suggests a multi-axis ontology rather than a single hierarchy:

1. **Genealogical and kin relations:** parent-child, sibling, partnership/affinal and other specified relations; these form a relationship graph.
2. **Kinship classifications and kindreds:** ego-centred or culturally reckoned sets of relatives; potentially overlapping and not necessarily corporate.
3. **Descent-based groups:** lineage, clan and other locally meaningful descent formations where the scenario specifies descent principle, membership rule and collective functions.
4. **Family/domestic alliances:** family formations involving kinship and socially recognised partnerships, care and obligations; may span households.
5. **Households/domestic groups:** dynamic units of residence, provisioning, production, consumption and/or care, with each dimension separately recorded.
6. **Residential aggregations:** camps, settlements and other co-residential formations, with spatial location and time-bounded composition.
7. **Activity/task groups:** parties or teams assembled for specified activities, potentially overlapping and short-lived.
8. **Cooperative and mutual-aid groups:** formations organised around repeated assistance, shared production, pooled risk, resource management or reciprocal obligations.
9. **Corporate, political or institutional groups:** entities with recognised membership, rules, roles, decision procedures, authority, sanctions, property or collective representation.
10. **Ritual, ceremonial, age-grade or other culturally constituted associations:** include only where evidence and scenario scope justify them.
11. **Wider communities and identity formations:** linguistic, ethnic, territorial or other collective identities may be meaningful but are not automatically face-to-face or corporate groups. They may need representation as affiliations, categories or network structures rather than ordinary bounded groups.

This list is an analytical inventory for further research, not a proposal that all types must exist in every scenario or in the first release.

## 4. Hunter-gatherer relevance and cautions

The literature is particularly relevant to the project's early social-organisation questions, but it does not support one universal band model. Published work describes distinctions among residential groups, daily foraging parties and wider communities, with fission-fusion and movement between camps. More recent research cautions that residential and foraging groups may be fluid and composed substantially of non-close-relatives, while networks extend across larger populations. These findings argue against hard-coding kinship as the sole basis of group membership or assuming local groups are permanently nested within a small bounded community.

Scenario definitions should therefore be able to specify different initial social arrangements, and experiments should allow kinship, residence, activity, cooperation and wider affiliation to vary independently.

## 5. Implications for initialisation and emergence

The same formal type definitions should support both entry routes:

- **Scenario initialisation:** the user supplies entities, memberships, relations, roles, locations, rules and relevant evidence. Validation checks consistency against the selected type's definition and required properties.
- **Emergence during a run:** modelled events and relations provide evidence for group formation. A recognition rule determines when a candidate formation qualifies as a group of a particular type. The recognition process must be observable and auditable.

Do not automatically turn every network cluster into a group. The model should distinguish a candidate formation, a recognised group and a mere set/category. Recognition may require sustained interaction, shared activity, mutual obligations, explicit self-identification, collective rules or another type-specific criterion. Criteria and temporal persistence requirements remain open research decisions.

## 6. Recommended common data model

A future implementation specification should consider representing these separately:

- **Group type definition:** stable type identifier, literature/source references, definition, required/optional properties, membership and recognition criteria, allowed lifecycle operations and version.
- **Group instance:** stable identity, type, formation time, status, continuity/provenance and applicable attributes.
- **Membership episode:** person/group IDs, membership basis, role, start/end time, entry/exit reason, evidence and confidence.
- **Kinship relation:** person endpoints, relation type, direction/reciprocity, social or genealogical basis, validity interval and source.
- **Residence episode:** person/household/camp, location and time interval, independent of group membership.
- **Activity participation:** person/group/activity, role, time interval and evidence.
- **Group relation:** links between groups, such as alliance, descent affiliation, fission, merger, conflict or cooperation.
- **Recognition evidence:** events/observations supporting or challenging the classification of a candidate group.

These are conceptual data requirements, not approved API names or schemas. The existing distinction between individual, household and camp location identifiers must remain intact. Multiple simultaneous memberships should be supported; membership in one group must not imply membership in another.

## 7. Lifecycle and identity

A group type definition can remain stable while instances change. Group instances may gain or lose members, split, merge, become inactive, be reconstituted or dissolve. Group identity should not be inferred solely from membership overlap, location, size or software identifier. Continuity rules may differ by type: a descent group may persist through a recognised descent principle; an activity group may end when its task ends; a residential aggregation may change as people move; a corporate group may persist through rules and offices despite membership turnover.

Fission and merger should preserve provenance linking predecessor and successor entities without forcing the simulation to treat them as one unchanged group.

## 8. Recommendations for SCI-05

The following principles are supported as a basis for owner consideration:

1. Use literature-grounded, explicitly defined group types rather than an ad hoc list of labels.
2. Permit both initial scenario instantiation and in-run emergence using the same type definitions.
3. Separate kinship, family, household, residence, activity participation, cooperation, institutional membership and wider identity.
4. Permit overlapping simultaneous memberships.
5. Treat membership and group properties as dynamic.
6. Support group formation, persistence, fission, merger, inactivity and dissolution with explicit histories.
7. Distinguish candidate clusters/categories from recognised social groups; recognition criteria must be type-specific and evidence-based.
8. Do not impose one universal group hierarchy, one universal kinship system or one universal hunter-gatherer social structure.
9. Keep the detailed taxonomy open pending deeper literature review and owner approval.

## 9. Remaining research tasks

- Review comparative kinship literature, including kindred, descent, lineage, clan, affinal relations, adoption and fictive/social kinship.
- Review household/domestic-group scholarship across anthropology and archaeology.
- Review residential mobility, fission-fusion and activity-group evidence across multiple forager and non-forager cases.
- Review corporate groups, associations, political/ritual institutions and group boundary formation.
- Build a terminology matrix recording alternative definitions, disciplinary use, observable criteria, overlap and limitations.
- Identify which categories are entities, which are relations, which are affiliations and which are analytical classifications.
- Propose type-specific initialisation schemas and emergence/recognition tests only after the review.

## 10. Decision boundary

This review supports discussion of SCI-05 but does not itself approve the complete taxonomy, any particular group type for the first release, group formation/recognition algorithms, numerical thresholds, kinship or household mechanisms, or implementation. SCI-05 remains under discussion until the owner approves its principles and any required follow-on research decisions.
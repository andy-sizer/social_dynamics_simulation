# V3 Social Group Taxonomy Review 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-GROUP-TAX-001  
**Version:** 0.5  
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

## 11. Further literature findings — second research tranche

This tranche expands the first-pass review with comparative kinship research, household archaeology, social-identity/group-formation theory and empirical hunter-gatherer network studies.

### 11.1 Kinship should be represented as relations and culturally defined reckoning rules

Cross-cultural research distinguishes systems for reckoning kin, descent principles and post-marital residence. These are related but not interchangeable. Descent rules select particular intergenerational relationships as socially salient and can influence inheritance, alliance and marriage rules. A lineage is not simply every biological relative of an individual; it is a socially recognised descent formation under a specified rule. A clan may be a wider putative or symbolic descent grouping, and its boundary may not be established by a fully traceable genealogical chain.

Implication: model genealogical/social kin relations separately from descent-group membership. A scenario should be able to specify which kinship reckoning and descent rules apply; the model should not assume a universal patrilineal, matrilineal or bilateral system. Kinship can include adoption and socially recognised relations, not only biological parentage.

Sources: HRAF's comparative Residence and Kinship summary; OpenStax's cross-cultural account of descent; Segalen's treatment of kinship and kin groups; Ember, Ember and Pasternak's comparative study of conditions associated with unilineal descent.
- https://hraf.yale.edu/ehc/summaries/residence-and-kinship
- https://openstax.org/books/introduction-anthropology/pages/11-3-reckoning-kinship-across-cultures
- https://www.cambridge.org/core/books/abs/historical-anthropology-of-the-family/kinship-and-kinship-groups/9B14AA31496D3826DB77D56276C9471B
- https://www.journals.uchicago.edu/doi/10.1086/jar.30.2.3629640

### 11.2 Household is a contested analytical concept, not a simple residence container

The literature does not offer one universally accepted household definition. Some approaches emphasise co-residence and shared living space; others define households through combinations of production, distribution/consumption, property transmission and social reproduction. Archaeological work cautions against equating a house, a household and a family. In some cases a household's social/economic membership may extend beyond one building, while co-residents need not all belong to one family.

This means the model should not decide that everyone at the same coordinates belongs to one household, or that every household is a family. It may be necessary to represent several household functions separately: residence, provisioning, production, consumption, care, property/rights transmission and child socialisation. Which functions constitute a household in a particular scenario is a research and scenario-definition question.

Sources:
- Segalen, “The Domestic Group”, https://doi.org/10.1017/CBO9780511621864.003
- Hendon (1996), “Archaeological Approaches to the Organization of Domestic Labor”, https://doi.org/10.1146/annurev.anthro.25.1.45
- Wilk and Rathje (1982), “Household Archaeology”, https://eric.ed.gov/?id=EJ266337
- Nash, “Hearths, Grinding Stones, and Households: Rethinking Domestic Economy in the Andes”, https://doi.org/10.1111/j.1551-8248.2008.00003.x
- “Material Geographies of House Societies: Reconsidering Neolithic Çatalhöyük, Turkey”, https://www.cambridge.org/core/journals/cambridge-archaeological-journal/article/material-geographies-of-house-societies-reconsidering-neolithic-catalhoyuk-turkey/37275CACFF91D1D6FC6041A96EC452B8

### 11.3 Residential groups and activity groups can have different membership

The 2019 Bird et al. review and Martu case study directly challenge a simple nested-band model. In their analysis, residential groups and foraging groups had distinct compositions; both included many relationships between people who were not close biological relatives. Residential membership was fluid and supported wider interaction networks. Earlier comparative work across 32 present-day foraging societies likewise reported that most individuals in residential groups were genetically unrelated, while dispersal and residence patterns varied.

Implication: a camp/residential aggregation, a foraging party and a kin group must be independently representable. They may overlap, but one must not be inferred from another. The project should not hard-code the assumption that a residential group is a small extended family or that activity groups are subsets of one permanent residential unit.

Sources:
- Bird et al. (2019), https://doi.org/10.1016/j.jhevol.2019.03.005
- Hill et al. (2011), “Co-residence patterns in hunter-gatherer societies show unique human social structure”, https://pubmed.ncbi.nlm.nih.gov/21393537/

### 11.4 Group identity, relationships and collective organisation are distinct dimensions

Social identity research emphasises that group membership can involve a shared perception of “us” and recognition by others. Relational approaches emphasise ties and interaction among members. Organisational approaches focus on goals, roles, norms, authority, accepted obligations and capacity for coordinated action. These perspectives are complementary but not identical.

A group can be socially meaningful without having formal offices or a permanent institution. Conversely, a category such as a demographic class or broad identity label should not automatically be represented as a bounded group capable of acting collectively. Corporate-group scholarship also warns that a descent category does not automatically become a corporate unit; collective representation, recognised boundaries or organised relations with other units may be needed.

Implication: avoid one universal group-emergence test. Different group types may be recognised through different combinations of:
- member or external recognition/identity;
- sustained relationships or interaction;
- shared activity or purpose;
- mutual obligations and norms;
- roles, decision procedures or collective representation;
- continuity over a relevant time interval.

Not every type needs every criterion. A kinship category may be recognised by a reckoning rule; a task party by coordinated participation; a corporate group by membership rules and collective procedures. These are candidate dimensions for future operational definitions, not approved thresholds.

Sources:
- Turner, “Social identification and psychological group formation”, https://doi.org/10.1017/CBO9780511759154.008
- De Dreu, Gross and Romano (2023), “Group Formation and the Evolution of Human Social Organization”, https://doi.org/10.1177/17456916231179156
- Ashforth and Mael (1989), “Social Identity Theory and the Organization”, https://doi.org/10.5465/amr.1989.4278999
- “Some muddles in the models” (discussion of segment, descent category and corporate unit), https://www.journals.uchicago.edu/doi/10.14318/hau1.1.018

### 11.5 Emergence mechanisms should be hypotheses, not baked-in universal rules

Recent theoretical work on group formation proposes that socio-ecological interdependence, cooperation, reciprocity, reputation and partner selection can contribute to stable coalitions and groups. Agent-based research has also shown how repeated partner choice based on successful interactions can generate persistent social structure and kin-structured networks over generations. These are candidate mechanisms and model results, not proof of one universal pathway.

Implication: the simulation should support alternative, independently switchable hypotheses for group formation and persistence. It should not assume that kinship always precedes cooperation, that cooperation always creates identity, or that resource competition necessarily creates groups.

Sources:
- De Dreu, Gross and Romano (2023), https://pmc.ncbi.nlm.nih.gov/articles/PMC10913362/
- “Simple foraging rules in competitive environments can generate socially structured populations” (2018), https://pmc.ncbi.nlm.nih.gov/articles/PMC5980395/

## 12. Revised synthesis for the simulation

The second tranche strengthens the case for a multi-axis model and adds several safeguards:

1. Represent kin relations, descent rules and descent-group membership separately.
2. Do not treat family, household, house/building, residence and domestic production as synonyms.
3. Permit a household's functional membership and its co-residential membership to differ where the scenario's definitions require it.
4. Represent residential aggregations and activity/task groups independently.
5. Treat social identity, relational ties and collective organisation as separate evidence dimensions.
6. Do not infer a corporate group from a descent category without additional organisational criteria.
7. Make emergence mechanisms competing hypotheses that can be experimentally varied, rather than universal rules.
8. Keep group type definitions stable and versioned, while group instances, membership and relationships change through time.
9. Preserve overlapping memberships and links between groups, including alliances, fission, merger and conflict.

## 13. Proposed next research deliverable

Before approving a final taxonomy, prepare a comparative terminology matrix. For each candidate term, record: disciplinary definitions; whether it denotes a relation, category, bounded group, residential unit, activity unit or corporate entity; membership basis; whether membership is individual-specific or shared; spatial assumptions; typical duration; collective functions; evidence needed for initialisation; and evidence needed for emergence recognition.

The matrix should compare at least family, kindred, lineage, clan, household/domestic group, residential group/camp, activity/foraging party, cooperative group, corporate group and wider community/identity. It should explicitly document disagreements and culturally specific usages rather than forcing a single definition.

## 14. Decision boundary — second tranche

These findings refine the research basis for SCI-05 but do not settle the taxonomy or approve implementation. The owner-approved principles remain: initial scenario specification and in-run emergence must use the same formally defined group types; individuals may belong to multiple groups simultaneously; and the taxonomy is to be settled after research. All operational definitions, first-release inclusions, emergence thresholds and mechanisms remain subject to owner review.


## 15. Comparative terminology matrix completed

Added V3-SCI-GROUP-MATRIX-001, version 0.1. The matrix compares genealogical relations, kinship networks, kindreds, descent categories, lineages, clans, families, households, co-residential groups, camps, activity/task parties, cooperative groups, corporate/institutional groups, ritual/age-grade associations and wider identity/community formations.

The matrix makes an explicit ontological distinction between relations, networks, categories/affiliations, spatial or activity aggregations, and organised/corporate groups. It records candidate membership bases, boundedness, relation to place/activity, and evidence relevant to scenario initialisation and emergence recognition. It highlights that overlapping memberships are broadly required, while particular descent systems may impose type-specific exclusivity; this must not be generalised to all affiliations. It also separates social identity from capacity for collective action.

The matrix is a comparative research aid, not a final taxonomy or implementation contract. The next research stage is to test these distinctions against comparative ethnographic case studies and refine type-specific definitions.


## 8. Additional research: tribe, nation, people and confederacy

The first terminology matrix omitted several important collective formations and labels. This review now distinguishes “tribe,” “Tribal Nation,” “nation,” “people,” and “confederacy/alliance” rather than adding them as interchangeable rows in a single hierarchy.

The terms have different histories and institutional meanings. “Tribe” remains in use as a formal legal/administrative term in the United States and is also part of some Indigenous communities' chosen official names. At the same time, it carries colonial and sometimes pejorative associations, and some style guidance recommends “people” or “nation” for general reference. There is no universal taboo or universal preference: the Smithsonian National Museum of the American Indian advises following the terminology used by the particular community. “Nation” can foreground sovereignty and political organisation, but it should not be applied indiscriminately where the relevant community does not use it or where the evidence does not support that political meaning.

The Sioux Nation / Oceti Sakowin example demonstrates the analytical problem. “Sioux” remains embedded in treaty, legal and administrative names, while Oceti Sakowin (“Seven Council Fires”) is preferred by many in contemporary contexts. A U.S. Forest Service assessment describes Oceti Sakowin as an alliance of Lakota and Dakota groups but cautions that the historical evidence does not establish a single higher political organisation in the sense sometimes assumed. Present-day constituent Tribal Nations have distinct governments. Therefore a simulation should distinguish shared peoplehood/identity, constituent communities and governments, alliance/confederacy arrangements, and external historical/legal labels.

**Proposed analytical treatment:** represent the underlying attributes separately—identity and self-designation; political citizenship/membership; governance and decision procedures; territorial authority/rights; constituent units; alliance relationships; and source/provenance of external names. A context-specific formation may require several linked entities, not one universal “tribe” or “nation” class.

This is a terminology and ontology research finding, not an approved first-release type or implementation contract. SCI-05 remains open.

### Additional references

- Smithsonian National Museum of the American Indian, [The Impact of Words and Tips for Using Appropriate Terminology](https://americanindian.si.edu/nk360/informational/impact-words-tips).
- U.S. Forest Service, [Black Hills National Forest Revised Forest Assessment: Areas of Tribal Importance](https://www.fs.usda.gov/sites/nfs/files/legacy-media/blackhills/2023.10%20BKNF%20AreasTribalImportance%20revised.pdf).
- Native American Rights Fund, [Frequently Asked Questions about Native American People and Tribal Nations](https://narf.org/frequently-asked-questions/).
- U.S. Geological Survey, [Tribal-Related Guidance for USGS Authors](https://www.usgs.gov/office-of-science-quality-and-integrity/tribal-related-guidance-usgs-authors).
- American Psychological Association, [Inclusive Language Guidelines](https://www.apa.org/about/apa/equity-diversity-inclusion/language-guidelines).


## 9. Regional comparison: Europe, Africa and Australia

A further comparative review extends the terminology analysis beyond the Sioux Nation / Oceti Sakowin example.

**Europe:** “Tribe” remains common in some ancient and early medieval historical descriptions, but ancient ethnonyms and terms such as ethnos, gens and natio do not map neatly onto modern ethnic or political categories. Some named formations were political communities, alliances or kingdoms; identities and membership could change. Archaeological culture alone cannot establish ethnic identity.

**Africa:** “Tribe” is especially contested as a default descriptor because colonial administrations and scholarship often fixed fluid affiliations into territorial, ethnic and chiefly units. However, the historiography does not support a simplistic claim that all identities were colonial inventions: precolonial identities and institutions had their own histories and were reinterpreted, reshaped and sometimes codified under colonial rule. African histories include kingdoms and states, political communities, language groups, descent affiliations, trade networks and overlapping identities.

**Australia:** Contemporary guidance emphasises the diversity of Aboriginal and Torres Strait Islander peoples and recommends using specific Nation, island, community or language-group names when known and appropriate. “First Nations” and “Aboriginal and Torres Strait Islander peoples” are broad collective terms, not a single homogeneous identity. Some communities use “tribe”; other guidance recommends alternatives. Identity can involve overlapping connections to Nation, clan, family, community, island, language and Country. Torres Strait Islander peoples must not be subsumed under Aboriginal identity.

**Cross-regional conclusion:** the same methodological caution applies everywhere, but the historical and political reasons differ. “Tribe” is not a universally forbidden word; it is often imprecise and carries specific colonial or hierarchical associations in some contexts. “Nation” is not a universal neutral replacement because it may imply political sovereignty or a self-designation that does not fit. Prefer documented self-designations and distinguish external labels, identity, kinship, language, residence, territory, governance and alliance.

The expanded comparative matrix is V3-SCI-GROUP-MATRIX-001 version 0.3. This remains research synthesis; SCI-05 is still open and no final taxonomy or implementation is approved.

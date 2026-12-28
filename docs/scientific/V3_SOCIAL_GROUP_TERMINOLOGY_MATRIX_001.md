# V3 Social Group Terminology Matrix 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-GROUP-MATRIX-001  
**Version:** 0.3  
**Status:** RESEARCH SYNTHESIS — candidate analytical distinctions; not an approved taxonomy or implementation contract  
**Date:** 27 December 2026  
**Supports:** SCI-05 and V3-SCI-GROUP-TAX-001

## 1. Purpose and method

This matrix compares candidate social-organisation concepts by what they denote, how membership is constituted, whether the concept is a bounded group or a relation/category, how it relates to place and activity, and what evidence could support scenario initialisation or in-run recognition.

It is a structured literature synthesis, not a systematic review. Terms vary across theoretical traditions and ethnographic settings. The table records common analytical uses and cautions rather than claiming universal definitions. Local scenario terminology must be documented with its own operational definition.

## 2. Comparative terminology matrix

| Candidate term | What it primarily denotes | Membership basis | Bounded group? | Place/activity relation | Initialisation evidence | Emergence/recognition evidence |
|---|---|---|---|---|---|---|
| Genealogical relation | Directed or symmetric relationship between persons (e.g. parent-child, siblingship) | Genealogy, socially recognised parenthood or other specified relation | No; it is a tie, not a group | No necessary co-residence | Person IDs, relation type, source, validity interval, certainty | Birth, adoption, partnership, socially recognised change or imported observation; relation events and provenance |
| Kinship network | Network of culturally reckoned relations, potentially including affinal/adoptive/social kin | Scenario's kin reckoning and terminology | Usually not one bounded group; may be ego-centred | Can connect multiple households and locations | Kinship rules, named relations, ego-centred network or population-wide ties | New relations recognised or recorded; network changes. Do not assume a single common membership list |
| Kindred | Ego-centred set/network of recognised relatives, commonly bilateral | Relationship to a focal person under local kin reckoning | Generally not one corporate group; membership varies with ego | No necessary residence or common activity | Focal person and culturally specified inclusion rules/known ties | New recognised relations or changes in the ego's reckoned kin set; each ego's kindred may differ |
| Descent category / affiliation | Status or category assigned through a descent rule | Matrilineal, patrilineal, cognatic/ambilineal or locally specified descent principle | Not necessarily an active or corporate group | Members may be dispersed and need not assemble | Descent rule, reference ancestor/line and individual affiliation | Birth, adoption or recognised affiliation change under the specified rule; do not infer collective action |
| Lineage | Descent group whose members conventionally trace links to a known/traceable ancestor | Locally recognised descent rule and genealogical links | Often bounded; corporate activity varies | May share land, ritual, property or obligations, but co-residence is not definitional | Genealogy/descent rule, membership, collective functions if any | New descent links/affiliations and recognition; evidence of shared action/property needed before treating as corporate |
| Clan | Wider descent formation often linked to a common presumed or remote ancestor; terminology varies | Claimed or culturally recognised descent/ancestral affiliation | May be broad and weakly corporate; definitions differ | Can span settlements and subgroups | Local definition, affiliation rule, named identity and any constituent lineages | Recognition, affiliation or reclassification under local rules; do not assume all members know or act together |
| Family | Culturally defined domestic/kin/social alliance formation; definitions vary widely | Kinship, partnership, parenthood, adoption, care and local social recognition | Often bounded for particular purposes, but boundaries vary by function | May span households and locations | Scenario-defined family relationships, care/obligation links and local definition | Formation/change of partnerships, parenthood, adoption, care and recognition; avoid universal nuclear-family assumption |
| Household / domestic group | Socioeconomic and/or domestic unit organised around some combination of production, distribution, consumption, property transmission, reproduction and care | Participation in specified domestic functions; kinship may or may not be required | Often operationally bounded for selected functions; boundaries depend on definition | Often associated with residence but not reducible to a building or co-residence | Explicit membership and separately specified domestic functions; residence is one possible attribute | Changes in shared production, provisioning, consumption, care, property/rights or domestic organisation; residence alone is insufficient |
| Co-residential group / housefull | People sharing a dwelling or residential space for a specified interval | Shared physical residence | Bounded by time/place definition | Defined by residence, not necessarily kinship or shared economy | Residence episodes and spatial/dwelling identifier | Arrival/departure and residence interval; do not automatically equate with household |
| Camp / residential aggregation | Spatially situated group of people occupying a camp/settlement over an interval | Presence/residence under scenario-specific rules | Temporally bounded aggregation; may have fluid membership | Directly spatial; may include multiple households and visitors | Camp instance, location, person residence episodes and time | Movement, arrival/departure, fission/aggregation and camp relocation; membership does not imply kinship |
| Activity / task group / party | People coordinating for a particular task (foraging, hunting, travel, defence, ritual, exchange, construction) | Participation, task role and coordination | Usually bounded by activity/time, but may recur | Defined by activity; may move across locations | Task definition, participants, roles, planned duration | Joint participation/coordination events; repeated activity can create persistence but should not automatically create a permanent group |
| Cooperative / mutual-aid group | Formation organised around repeated assistance, pooled risk, shared production or reciprocal obligations | Participation and recognised cooperative commitments | May be informal or formally bounded | May be local or distributed; activity-specific | Shared rules/commitments, resource or assistance relations | Repeated cooperation, obligations, mutual recognition and continuity; distinguish one-off helping from stable group formation |
| Corporate / institutional group | Entity capable of collective action, ownership, representation or rule-governed decisions | Recognised membership, rules, offices/roles, rights and obligations | More clearly bounded where corporate status is established | May own/use resources or exercise authority across locations | Membership rules, decision procedures, property/rights, representatives and obligations | Formation/recognition of rules, collective decisions, common property, sanctions or representation; descent affiliation alone is insufficient |
| Ritual / ceremonial / age-grade association | Culturally constituted association or status formation | Initiation, age grade, ritual status, participation or local rules | Varies; may be episodic, enduring or restricted | May assemble periodically and span residential units | Local institution and eligibility/status rules | Initiation, status transitions, repeated ritual participation and recognition |
| Wider community / identity formation | Shared identity, belonging or category (territorial, linguistic, ethnic, political or other) | Self-identification, external recognition, shared history or categorisation | Not necessarily a bounded face-to-face group or collective actor | Can be geographically dispersed | Scenario-defined identity labels, affiliation and boundaries | Changes in identification, recognition, boundary-making and collective organisation; identity alone does not prove coordinated action |

## 3. Cross-cutting distinctions

### 3.1 Relation, network, category, aggregation and corporate actor

The model should not assume every social concept is a GroupInstance of the same ontological kind. At minimum, distinguish:
- **Relations:** ties between persons or groups (kinship, alliance, exchange, conflict).
- **Networks:** connected sets of relations, potentially ego-centred and overlapping.
- **Categories/affiliations:** membership statuses assigned by cultural or scenario rules, without necessary collective activity.
- **Aggregations:** people co-present in a place or activity for a bounded interval.
- **Organised/corporate groups:** entities with recognised membership and some capacity for coordinated action, representation, property or rule-governed decisions.

A later API may share a common identity/history envelope while retaining type-specific semantics. This is a design hypothesis, not an approved schema.

### 3.2 Membership basis and overlap

Multiple membership is normal across independent dimensions: an individual may be in a household, camp, kinship network, descent affiliation, activity party and cooperative association at the same time. Some specific descent rules may define exclusive membership in one descent set, but this must not be generalised to all group memberships. The system should allow type-specific cardinality constraints while permitting broad overlap across types.

### 3.3 Place and location

Do not infer household, family or kinship from shared coordinates. Record residence episodes independently from social memberships. Preserve the project's separate individual, household and camp location identifiers. A group may be spatially distributed; an aggregation may be co-located without being a durable social group.

### 3.4 Identity and collective action

Self-identification and external recognition can be important evidence of social identity, but identity does not automatically establish a group capable of collective action. Collective action may require coordination, roles, decision rules, obligations or representation. Conversely, task groups can coordinate without a strong enduring identity.

### 3.5 Time and lifecycle

Membership, participation, residence and affiliation need time intervals and histories. A household may persist while its members change; a camp may dissolve when people disperse; a task party may end when its task is complete; a corporate group may persist through member turnover. Fission/merger provenance should not imply that every successor is numerically identical to its predecessor.

## 4. Implications for scenario initialisation

A scenario author should be able to specify:
1. which conceptual domains are represented;
2. which local type definitions and terms are being used;
3. how persons qualify for each membership or relation;
4. whether membership is fixed, rule-derived or dynamic;
5. relevant roles, rights, obligations and collective functions;
6. spatial/residential links separately from social links;
7. evidence source, certainty and temporal validity.

Validation should check consistency against the selected type definition without imposing a universal social taxonomy. An initial scenario may include groups that the simulation will not itself generate; this should be explicit.

## 5. Implications for emergence recognition

The simulation should not automatically convert every connected component, repeated interaction cluster or co-located set into a group. Recognition should be type-specific and supported by evidence. Candidate evidence dimensions include:
- a qualifying relation or descent rule;
- sustained joint activity or coordination;
- repeated cooperation or mutual obligations;
- self-identification and external recognition;
- shared norms, roles or decision procedures;
- collective representation, ownership or action;
- persistence over a type-appropriate interval.

A group-formation hypothesis must specify which evidence dimensions it uses, what events change membership, what distinguishes candidate from recognised status, and what falsifies or dissolves the formation. No universal numeric threshold is recommended at this stage.

## 6. Research caveats and disagreements

- Kinship terminology and descent-group labels vary by discipline and ethnographic context; lineage and clan are not used identically by all authors.
- Household is especially contested: residence-based, domestic-function and economic-activity definitions overlap but are not equivalent.
- A kindred is often ego-centred and should not be modelled as a universal shared membership roster.
- Descent affiliation need not imply co-residence, frequent interaction or corporate action.
- Hunter-gatherer group organisation should not be reduced to a single nested band/community/society hierarchy.
- Group-formation theories are competing explanatory approaches, not a settled universal mechanism.

## 7. Preliminary research recommendation

For SCI-05, adopt a layered ontology with type-specific definitions, rather than a single flat taxonomy. First specify relations, networks, affiliations/categories, spatial/activity aggregations and corporate groups as distinct conceptual domains. Then develop locally configurable group-type definitions within those domains. This is a recommendation for owner consideration, not an approved design decision.

The next research stage should test this framework against a broader comparative sample of ethnographic cases, particularly cases where residence, descent, domestic economy and activity membership diverge. It should also examine how informal groups become recognised institutions and how groups split, merge or persist through membership change.

## 8. Selected literature and reference links

- Human Relations Area Files, Ember, Droe & Russell, [Residence and Kinship](https://hraf.yale.edu/ehc/summaries/residence-and-kinship).
- Fortunato (2019), [Lineal kinship organization in cross-specific perspective](https://pmc.ncbi.nlm.nih.gov/articles/PMC6664128/), Philosophical Transactions of the Royal Society B.
- Segalen (1986), [Kinship and Kinship Groups](https://doi.org/10.1017/CBO9780511621864.004), Historical Anthropology of the Family.
- Parkin (2012), [Kinship](https://doi.org/10.1093/obo/9780199766567-0066), Oxford Bibliographies in Anthropology.
- Bird et al. (2019), [Variability in the organization and size of hunter-gatherer groups](https://doi.org/10.1016/j.jhevol.2019.03.005), Journal of Human Evolution.
- Hill et al. (2011), [Co-residence patterns in hunter-gatherer societies show unique human social structure](https://pubmed.ncbi.nlm.nih.gov/21393537/), Science.
- Wilk & Rathje (1982), [Household Archaeology](https://eric.ed.gov/?id=EJ266337).
- Hendon (1996), [Archaeological Approaches to the Organization of Domestic Labor](https://doi.org/10.1146/annurev.anthro.25.1.45).
- Nash (2009), [Archaeological households and domestic areas](https://libres.uncg.edu/ir/uncg/f/D_Nash_Household_2009.pdf).
- Ashforth & Mael (1989), [Social Identity Theory and the Organization](https://doi.org/10.5465/amr.1989.4278999).
- AnthroBase, [Corporate group](https://www.anthrobase.com/Dic/eng/def/corporate-group.htm).

## 9. Decision boundary

This matrix is a research aid for SCI-05. It does not approve the complete taxonomy, API schemas, a universal group ontology, first-release inclusion of any candidate type, emergence algorithms, numeric thresholds or source-code implementation. Owner approval remains required before those decisions are adopted.


## 10. Tribe, Tribal Nation and nation

These terms require separate treatment. They are not interchangeable synonyms for a generic social group, and neither should be used as a universal evolutionary stage.

| Term | Common analytical or institutional use | Membership / organisation | Main caution for V3 |
|---|---|---|---|
| Tribe | A historically widespread anthropological and colonial-administrative label; in some contemporary settings also a community's own chosen name or a formal legal designation | Highly variable: may refer to a people, political community, confederation, or legally recognised Indigenous government | Do not use as a universal type defined by size, kinship, technology, or a presumed stage between band and state. Record the community's own terminology and the historical/legal context. |
| Tribal Nation | In United States usage, commonly denotes an Indigenous political community with inherent sovereignty and its own government; also used in government-to-government legal and administrative contexts | Political citizenship, governance, law, territory/rights and recognised political authority may be central | Treat as a political/institutional form, not merely a larger ethnic or residential group. Legal recognition by an external state is not the same thing as the community's existence or legitimacy. |
| Nation | May denote a sovereign political community, a people with shared identity/history, or a modern state; these meanings overlap but are not identical | May involve collective identity, political institutions, sovereignty, territory, citizenship or claims to self-determination | Never infer statehood, centralised government, fixed borders or uniform identity from the word alone. Define the particular use. |
| People / Indigenous People | A collective peoplehood or identity, often with historical continuity and self-identification; may or may not be organised as one corporate political actor | Self-identification, external recognition, shared history, language, culture, territory or political affiliation in varying combinations | A people may contain several nations, governments, communities or local groups; conversely, political boundaries need not map neatly onto cultural identity. |
| Confederacy / alliance | A relationship among constituent communities or polities that coordinate for specified purposes | Constituent groups retain some identity or autonomy while coordinating through agreed institutions, councils, leaders or practices | Model constituent entities and the alliance separately; do not assume a single unitary government or permanent membership. |

### 10.1 Are the words outdated or taboo?

There is no universal prohibition. Contemporary guidance is context-sensitive:

- The Smithsonian National Museum of the American Indian advises using the specific community's own collective name and notes that “tribe” and “nation” can be used interchangeably in some settings but carry different meanings for many Native people. Preferences vary among communities and even individuals.
- Some academic and institutional style guidance recommends “people” or “nation” rather than “tribe” when speaking generally about Indigenous communities, because “tribe” carries colonial and sometimes pejorative associations.
- In United States law and government administration, “Tribe” remains an established formal term. Some Indigenous governments use it in their official names; others use “Nation,” “Pueblo,” “Band,” “Community,” “Oyate,” or their own language's name. “Tribal Nation” is also used to foreground political sovereignty.
- “Nation” is not automatically the neutral replacement in every case: it can imply a political status or institutional structure that may not fit a particular community. The community's own name and preferred terminology take precedence.

For V3 prose, use a named people/community/nation where known. Use “tribe” only when it is the documented self-designation, formal legal term, or historically specific term being discussed; explain the context. Avoid using “tribe” colloquially for any small or supposedly primitive group.

### 10.2 The Sioux Nation / Oceti Sakowin example

“Sioux” is a historically established umbrella label used in legal, historical and external descriptions for Lakota and Dakota peoples and related groupings; it is not a simple substitute for each community's own name. The United States Forest Service's Black Hills assessment reports that Oceti Sakowin (“Seven Council Fires”) is preferred by many in place of “Sioux,” while retaining “Sioux” when referring to treaties, laws and court decisions. The same assessment describes Oceti Sakowin as an alliance of Lakota and Dakota groups, while cautioning that the historical evidence does not establish a single higher political organisation in the sense sometimes assumed. Modern constituent Tribal Nations have their own distinct governments and official names.

This example illustrates why V3 must separate:
1. a peoplehood or shared identity;
2. constituent communities and political nations;
3. a confederacy/alliance and its coordination arrangements;
4. external labels used in treaties, legal records or scholarship.

The model must not collapse these into one “tribe” or “nation” object without context-specific evidence. Nor should it presume that a historical alliance and present-day governments are the same institutional entity.

## 11. Terminology policy proposed for V3 documentation

1. Prefer the specific self-designation of the people/community being described.
2. Preserve official legal names when discussing laws, treaties, government recognition or historical records, and explain when the name is an external or inherited label.
3. Treat “tribe,” “nation,” “people,” “band,” “Pueblo,” “confederacy” and similar terms as context-bearing labels, not universal ontological classes.
4. Record both the source term and a normalised analytical description; never silently replace a community's chosen name.
5. Separate cultural identity, political citizenship, territorial authority, collective governance and alliance membership in the underlying concepts.
6. Do not impose a band → tribe → chiefdom → state progression or define these formations solely by population size.

## 12. Additional sources

- Smithsonian National Museum of the American Indian, [The Impact of Words and Tips for Using Appropriate Terminology](https://americanindian.si.edu/nk360/informational/impact-words-tips).
- U.S. Forest Service, [Black Hills National Forest Revised Forest Assessment: Areas of Tribal Importance](https://www.fs.usda.gov/sites/nfs/files/legacy-media/blackhills/2023.10%20BKNF%20AreasTribalImportance%20revised.pdf), especially discussion of Oceti Sakowin and use of “Sioux”.
- Native American Rights Fund, [Frequently Asked Questions about Native American People and Tribal Nations](https://narf.org/frequently-asked-questions/).
- U.S. Geological Survey, [Tribal-Related Guidance for USGS Authors](https://www.usgs.gov/office-of-science-quality-and-integrity/tribal-related-guidance-usgs-authors).
- American Psychological Association, [Inclusive Language Guidelines](https://www.apa.org/about/apa/equity-diversity-inclusion/language-guidelines).

## 13. Decision boundary

The terminology analysis does not approve a “tribe” or “nation” type for first-release implementation. Whether V3 represents a particular formation as an identity, political community, corporate group, alliance/confederacy, or several linked entities must depend on its documented properties and the scientific scenario. SCI-05 remains open.


## 14. Regional and historical terminology: Europe, Africa and Australia

The terms “tribe”, “people”, “nation”, “ethnic group” and related labels have different histories across regions. They must not be treated as universal scientific types.

### Europe: ancient and early medieval formations

“Tribe” remains a conventional term in some historical writing (for example, Celtic, Germanic or Thracian tribes), but it can conceal uncertainty about the underlying entity. Greek and Roman ethnonyms may be outsider labels; ancient terms such as ethnos, gens and natio do not map cleanly onto modern concepts. Some named formations were political communities, alliances or kingdoms rather than bounded ethnic populations. Archaeological material cultures do not independently prove a shared ethnic identity. Group names, membership and political structure could change over time.

**V3 implication:** retain “tribe” when it is a historically sourced label, but record source, period, endonym/exonym status and the evidenced social or political structure. Prefer “people”, “polity”, “confederation”, “community” or a named formation when that is more accurate.

### Africa: colonial classification and precolonial continuity

“Tribe” has a particularly contested history in African studies because colonial administration and scholarship often treated diverse, overlapping affiliations as fixed territorial units with uniform culture, customary law and chiefly authority. Research on the creation and codification of tribal identities shows both colonial restructuring and the persistence/reinterpretation of precolonial institutions. It is inaccurate either to treat all African ethnic identities as timeless and fixed or to claim that colonialism invented them wholesale.

Precolonial African formations include kingdoms and states (for example Asante and Buganda), political communities, language communities, descent affiliations, trading networks and more fluid local identities. The term “ethnic group” is not automatically neutral or timeless either; ethnonyms and boundaries have histories.

**V3 implication:** do not use “tribe” as the default label for African peoples. Record local self-designations, historical ethnonyms, political allegiance, language, descent, territory and colonial administrative classifications separately. Distinguish precolonial institutions from later codified or reconfigured versions.

### Australia: First Nations, Country and local self-identification

Australian terminology guidance stresses the diversity of Aboriginal and Torres Strait Islander peoples and recommends specificity: use a particular Nation, island, community or language-group name when known and appropriate. “First Nations” and “Aboriginal and Torres Strait Islander peoples” are broad collective terms, not evidence of one homogeneous identity. Some communities use “tribe” or related terms; other guidance recommends alternatives such as Nation, people, language group or community. Preferences are not uniform.

Identity may be connected to Nation, clan, family, community, island, language and Country, and these affiliations may overlap. Torres Strait Islander identities and island connections must not be subsumed under Aboriginal identity.

**V3 implication:** allow multiple overlapping identity, kinship, language, community and Country affiliations. Record local terminology and its source; do not infer a universal clan/Nation hierarchy or map identity solely from current residence.

### Comparative caution

The regional differences concern terminology, histories of classification, political institutions and self-identification—not different underlying human capacities or a universal evolutionary sequence. No region should be represented as a default baseline for another.

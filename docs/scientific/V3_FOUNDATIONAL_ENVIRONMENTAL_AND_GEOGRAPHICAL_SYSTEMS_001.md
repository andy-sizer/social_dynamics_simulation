# V3 Foundational Environmental and Geographical Systems — Scientific Scoping Paper 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-ENV-001  
**Version:** 0.3 (environmental hazards and extreme events added)  
**Status:** PROPOSED — research framework only; no environmental mechanism, parameter, dataset, resolution or implementation is approved  
**Branch:** `v3.0.4`  
**Date:** 27 December 2026  
**Authority:** Scientific scoping document; subordinate to explicit owner decisions in V3-DEC-REG-001  
**Related documents:** V3-SCI-SCOPE-001; V3-SCI-SPEC-001

## 1. Purpose and foundational status

This paper establishes the physical and biological environment as a foundational domain of the V3 scientific model. Population, demographic, social, economic and cultural processes take place within environmental conditions that vary across space and time. Those conditions shape opportunities, constraints, risks and the costs of movement, subsistence, interaction and organisation.

The environment must not be treated as a decorative map, a fixed background, or a single resource-abundance parameter. Nor should it be treated as an external force that mechanically determines social outcomes. Environmental conditions affect human populations through multiple intermediate processes, while human populations can alter habitats, species distributions, vegetation, soils, water systems, fire regimes and other environmental processes. The model should therefore be conceived as a coupled human–environment system with explicit feedbacks, operating at multiple spatial and temporal scales.

The environmental foundation is a prerequisite for scientifically meaningful investigation of mobility, aggregation, settlement, subsistence, cooperation, conflict, group continuity, technological change and inequality. The quality of later social explanations is constrained by the adequacy of this lower-level representation.

This is a scoping framework, not a decision to build a full Earth-system, weather-forecasting or ecosystem simulator. The eventual model may use empirically grounded abstractions, external scenario inputs, reduced-order process models or combinations of these. The choice must follow scientific requirements, available evidence and resolution needs rather than convenience alone.

## 2. Conceptual architecture: connected environmental domains

The following domains must be separately identifiable in the scientific specification even where their processes are coupled.

### 2.1 Geography, geology and spatial structure

This domain describes the relatively persistent physical arrangement and characteristics of the landscape, including:

- landforms and terrain: elevation, slope, aspect, plains, valleys, plateaus, mountains and depressions;
- geological and geomorphological features: bedrock, sediment, landform formation, erosion and deposition;
- coastlines, islands, shorelines, wetlands, estuaries and marine/terrestrial interfaces;
- rivers, streams, lakes, springs, groundwater systems, watersheds and drainage networks;
- soils and substrate properties, including depth, texture, fertility, drainage and erosion susceptibility;
- spatial barriers, corridors, passes, navigable waterways and route structure;
- distance, adjacency, visibility, travel cost and access between locations;
- land cover and habitat configuration, where these are not better represented as dynamic ecological state.

Geography is not merely coordinates. Two locations at the same distance may have very different travel costs, seasonal accessibility, visibility, resource access and connectivity. The model should distinguish straight-line distance from effective movement cost and distinguish structural landscape connectivity from connectivity as experienced by a particular organism or population.

Geological and geomorphological change may operate much more slowly than social processes, but sudden events such as earthquakes, volcanic activity, landslides and coastal change can produce rapid local or regional effects. The relevant timescale must be explicit.

### 2.2 Meteorology and weather

Meteorology concerns atmospheric conditions and processes over short timescales. Candidate variables and events include:

- air temperature and temperature extremes;
- precipitation amount, intensity, duration and form;
- humidity, cloud cover, solar radiation and evapotranspiration drivers;
- wind speed, direction and severe wind events;
- storms, heatwaves, cold spells, heavy rainfall, snow and ice where applicable;
- short-duration drought conditions and sequences of unusually wet or dry periods;
- local and regional weather variability, including orographic and coastal effects.

Weather affects immediate exposure, travel, work, safety, water availability, fire risk, animal behaviour and the timing or feasibility of activities. A single storm or heatwave is not the same phenomenon as a long-term climatic shift. The model should not use an annual average to conceal short-lived extremes where those extremes matter to survival, mobility or resource access.

### 2.3 Climate and palaeoclimate

Climate describes statistical patterns and variability in weather over longer periods. Relevant dimensions include:

- seasonal cycles and their reliability;
- long-term means, ranges, variance and extremes;
- interannual and multi-decadal variability;
- drought frequency, duration and spatial extent;
- temperature and precipitation regimes;
- monsoon, trade-wind, ocean-atmosphere and other regional circulation patterns where relevant;
- climatic gradients and transitions across regions;
- long-term climatic shifts and abrupt climate events;
- palaeoclimate conditions appropriate to the simulated historical or prehistoric period.

Climate should not be represented only by average temperature and average rainfall. Variability, predictability, seasonality, extremes and spatial covariance may be at least as important as means. The same average annual rainfall can produce very different ecological and social conditions depending on its timing, intensity, reliability and distribution.

For deep-time or long-horizon experiments, modern climate normals must not be silently substituted for past conditions. Palaeoclimate reconstruction is uncertain and proxy-dependent. The model should preserve the provenance, temporal resolution, spatial resolution and uncertainty of any reconstructed climate inputs.

### 2.4 Ecology and biological systems

Ecology concerns living organisms, populations, communities, habitats and their interactions with one another and the physical environment. Relevant components include:

- vegetation communities, plant species, seasonal growth and productivity;
- wild animal populations, species ranges, migration, breeding cycles and population dynamics;
- aquatic and marine resources and ecosystems;
- biodiversity, food webs, predator–prey relations, competition, mutualism and disease ecology;
- habitat availability, quality, fragmentation and succession;
- soil organisms, nutrient cycling, decomposition and ecosystem processes;
- fire ecology and the relationship between vegetation, climate, ignition and fire regimes;
- ecological disturbance, recovery, resilience and regime shifts;
- domesticated species and human-managed ecological systems, when relevant to later model stages.

Ecological productivity and resource availability are not interchangeable. A landscape may have high annual biological productivity but low human-usable food availability, high seasonal variability, difficult access or strong competition. Species distributions and resource yields may shift with climate, hydrology, habitat change, human pressure and ecological interactions.

### 2.5 Resource fields and resource systems

Resources should be represented as spatially and temporally distributed fields or systems, not simply as a scalar abundance value attached to a group. Candidate resource classes include:

- food from wild plants, animals, aquatic systems and later domesticated production;
- fresh water and access to reliable water sources;
- fuel, timber, fibres, shelter materials and other biological materials;
- stone, clay, minerals, salt and other geological materials;
- land, habitat, productive areas and other spatially bounded opportunities.

Each resource class may require distinct properties:

- quantity, density and spatial concentration;
- quality, nutritional or functional value;
- seasonal timing and duration of availability;
- predictability and variance;
- regeneration, reproduction, replenishment and depletion rates;
- storage potential, perishability and storage losses;
- accessibility, travel cost and extraction effort;
- substitutability and complementarity with other resources;
- competition, exclusion, defensibility and congestion;
- sensitivity to weather, climate, ecological change and human harvesting.

Resource abundance must not be used as a proxy for predictability, concentration, accessibility, storability, renewability or monopolizability. These dimensions should remain separable so that their effects and interactions can be investigated.

## 3. Cross-domain causal relationships

The domains above are analytically distinct but causally connected. The scientific specification should map the main relationships rather than treating the categories as independent lists.

Examples include:

1. Terrain and geology influence drainage, soils, water storage, habitat distribution, travel routes and barriers.
2. Climate and weather influence river flow, soil moisture, vegetation productivity, fire conditions and animal movement.
3. Hydrology links precipitation, groundwater, surface water, wetlands, river systems, coastal processes and ecosystem productivity.
4. Ecology translates physical conditions into changing habitat, food webs, species abundance, resource renewal and disease-vector distributions.
5. Resource fields translate ecological and geological conditions into resources that are potentially usable by populations, subject to technology, knowledge, access and effort.
6. Human harvesting, burning, construction, land management, species movement and settlement can alter ecological and physical conditions.
7. Environmental changes can alter the location and reliability of resources, which can change mobility, aggregation, settlement, contact networks and social organisation.
8. Population density and technology can change the intensity and spatial reach of environmental impacts, creating feedbacks that vary through time.

These are candidate causal pathways, not universal deterministic rules. The strength, direction and timescale of effects may differ between environments and social systems.

## 4. Spatial and temporal scale

Environmental processes operate at different scales. The model must state which scales it represents and how information moves between them.

### 4.1 Spatial scales

Potential scales include:

- local resource patches and activity locations;
- daily foraging or travel catchments;
- residential territories and seasonal ranges;
- watersheds, ecological zones and landscape mosaics;
- regional climatic and biogeographic systems;
- continental or global boundary conditions.

A single uniform grid is not automatically the correct representation. Alternatives include raster cells, irregular landscape patches, networked locations, nested regions or hybrid representations. The eventual choice should reflect the processes being studied and the required movement and resource resolution.

Individual, household, camp and group locations must remain conceptually distinct from environmental location units. Social entities may move through, occupy or use multiple environmental locations; environmental cells or patches must not be conflated with social entities.

### 4.2 Temporal scales

At minimum, distinguish:

- sub-daily and daily weather;
- seasonal cycles and annual ecological production;
- multi-year resource variability and demographic response;
- decadal and multi-decadal climatic variability;
- centennial and millennial climatic, geomorphological and ecological change;
- abrupt disturbances whose duration may be short but whose consequences persist.

The simulation's social time step need not equal the native time step of every environmental process. A defensible coupling strategy may aggregate, interpolate or sample environmental processes, but must preserve the features relevant to the scientific question. Aliasing, smoothing and loss of extremes are explicit risks.

### 4.3 Spatial and temporal resolution are scientific choices

Resolution should be selected by sensitivity analysis and evidence, not by convenience alone. A coarse model may be adequate for broad regional comparisons but unable to represent local resource patchiness, barriers, travel routes or seasonal aggregation. A fine-grained model may create false precision where palaeoenvironmental evidence is weak.

The specification should require a declared resolution rationale, uncertainty statement and sensitivity assessment for each environmental data source or process.

## 5. Environmental variability, disturbance and change

The model should distinguish several kinds of environmental dynamics:

- regular seasonal cycles;
- stochastic short-term weather variation;
- recurring but irregular extremes;
- persistent multi-year or multi-decadal anomalies;
- gradual climatic trends and shifts;
- ecological succession and resource regeneration;
- local or regional ecological collapse and recovery;
- geophysical hazards such as earthquakes, volcanic eruptions, landslides and tsunamis where relevant;
- hydrological disturbances such as floods and prolonged droughts;
- human-caused environmental change.

A disturbance should be characterised by more than a binary event flag. Candidate attributes include spatial footprint, intensity, duration, onset, predictability, recurrence, affected environmental domains, resource consequences and recovery trajectory. The same event can have different effects in different locations because of terrain, habitat, season, infrastructure, technology, population distribution and social organisation.

Environmental shocks must not be assumed to produce a particular social response. Responses such as relocation, aggregation, dispersal, storage, cooperation, conflict, institutional change or population loss are outcomes to investigate, not predetermined event consequences.

## 6. Human–environment feedback and niche construction

The relationship is reciprocal. Humans respond to environmental conditions but can also modify them. Candidate processes include harvesting pressure, burning, vegetation management, construction, water management, species introduction or removal, domestication, cultivation, grazing and other forms of landscape modification.

These processes can alter resource abundance, habitat structure, biodiversity, soil and hydrological conditions, and the future costs and benefits of particular strategies. The model should distinguish incidental environmental impact from deliberate management where evidence and research questions justify doing so.

Human environmental modification must not be introduced as an assumed universal behaviour or as a fixed historical progression. Its presence, scale and effects should be conditional on specified practices, population size, technology, knowledge, ecological context and institutional arrangements.

## 7. Consequences for social and demographic research

The environmental foundation should make it possible to investigate, rather than predetermine, how environmental conditions relate to:

- population distribution, density, carrying constraints and demographic viability;
- birth, mortality, health, nutrition and exposure;
- mobility, migration, seasonal movement and route choice;
- residential aggregation, dispersal and settlement persistence;
- group size, group composition, fission, merger and continuity;
- contact opportunities, network connectivity and cultural transmission;
- cooperation, risk-sharing, competition and conflict;
- storage, exchange, production and technological adoption;
- territoriality, resource access, exclusion and control;
- within-group and between-group differentiation and inequality;
- vulnerability, resilience, adaptation, recovery and breakdown.

No single environmental variable should be treated as a sufficient explanation for a social outcome. Environmental effects may be mediated or moderated by demography, knowledge, technology, social networks, institutions and historical contingency.

## 8. Candidate environmental experimental factors and outcomes

The B9 programme should include environmental factors and interactions, while avoiding an unmanageable full factorial design before the factor catalogue is justified.

### 8.1 Candidate factor families

- spatial heterogeneity and patch size;
- terrain ruggedness, slope and elevation gradients;
- structural and functional connectivity;
- water availability and hydrological variability;
- temperature and precipitation means, variance and extremes;
- seasonality and predictability;
- ecological productivity and regeneration;
- species/habitat diversity and resource composition;
- resource abundance, concentration, accessibility and travel cost;
- storability, perishability and depletion;
- disturbance frequency, intensity, duration and spatial extent;
- rate and direction of environmental change;
- human environmental modification.

These are candidate dimensions, not approved model parameters. Some should be represented as scenario inputs or derived environmental fields rather than independent free parameters.

### 8.2 Candidate interaction hypotheses

The experiment design should be capable of testing interactions such as:

- climate seasonality × resource storability;
- precipitation variability × hydrological storage;
- temperature extremes × habitat suitability;
- terrain ruggedness × mobility cost;
- spatial patchiness × population density;
- resource concentration × monopolizability;
- resource predictability × storage capacity;
- ecological regeneration × harvesting pressure;
- environmental disturbance × social network connectivity;
- environmental change × mobility and technological flexibility;
- habitat connectivity × species movement and resource availability.

Interactions should be selected from causal reasoning and evidence, not added indiscriminately. B9 should use factorial or fractional-factorial designs with interaction-aware analysis rather than relying only on one-factor-at-a-time experiments.

### 8.3 Candidate environmental diagnostics

Potential outputs include:

- spatial and temporal resource availability and variance;
- environmental productivity and regeneration;
- water availability and hydrological state;
- habitat extent, suitability and connectivity;
- travel cost and accessible resource catchment;
- exposure to environmental extremes and disturbances;
- resource depletion and recovery;
- environmental state changes attributable to human activity;
- uncertainty and provenance metadata for environmental inputs.

These diagnostics should be available independently of social outcomes so that a social response can be related to the environmental conditions that actually occurred.

## 9. Evidence, reconstruction and uncertainty

The environmental foundation will require evidence from several disciplines, including climatology, palaeoclimatology, meteorology, geomorphology, hydrology, geology, ecology, palaeoecology, biogeography, archaeology and environmental history.

Potential evidence includes instrumental observations, remote sensing, geological records, sediment cores, pollen, phytoliths, charcoal, faunal remains, stable isotopes, tree rings, speleothems, lake and marine records, archaeological site distributions and ecological models. These sources differ in temporal resolution, spatial coverage, dating uncertainty, proxy sensitivity and inferential limits.

The project should maintain a traceable evidence catalogue recording, for each proposed environmental variable or relationship:

- source and citation;
- geographic and temporal coverage;
- observed, reconstructed, modelled or inferred status;
- spatial and temporal resolution;
- uncertainty and known limitations;
- transformation or downscaling applied;
- intended model use and the claims it can support.

Modern ecological or ethnographic observations must not be treated as direct substitutes for past environments or populations. Palaeoenvironmental reconstructions must not be presented as exact observations. Where evidence is insufficient, the model should expose uncertainty and compare plausible scenarios rather than silently filling gaps with arbitrary constants.

## 10. Modelling strategy and implementation boundary

A scientifically ambitious environmental foundation does not require the project to reproduce every physical process. The appropriate modelling level may differ by domain:

1. **Static or slowly changing spatial substrate:** geography, geology and persistent landscape structure.
2. **Externally forced environmental scenarios:** reconstructed or generated weather and climate sequences with explicit provenance.
3. **Reduced-order dynamic processes:** hydrology, ecological productivity, resource regeneration and disturbance where these directly affect research questions.
4. **Coupled endogenous processes:** human harvesting, habitat modification and other environmental feedbacks when their mechanisms are sufficiently specified.
5. **Optional higher-resolution specialist models:** linked or imported environmental models where required by a later research programme.

The model should avoid false precision and unnecessary duplication of mature climate or ecological models. It should also avoid a simplistic static resource layer if the research questions require seasonal, spatially heterogeneous or feedback-driven resource dynamics.

The environmental architecture should expose stable, documented interfaces for reading environmental state, querying accessibility and resources, applying approved human impacts, advancing environmental processes and recording provenance. API details and source-code structure belong in later architecture decisions after scientific scope and state requirements are settled.

## 11. Open scientific questions

The following questions remain open and require evidence review and owner decisions before implementation:

1. What historical and temporal domain should the first environmental scenarios represent?
2. What spatial extent and spatial resolution are necessary for the first scientific questions?
3. Which environmental processes must be endogenous, and which may initially be scenario-driven?
4. Which resource classes are essential to the first model, and which can be deferred?
5. How should seasonality, weather extremes and long-term climate variability be coupled to the model's social time step?
6. What is the minimum defensible representation of hydrology, vegetation and animal resources?
7. How should ecological regeneration, depletion and recovery be represented without assuming uniform rates?
8. Which geophysical and climatic disturbances belong in the first experimental programme?
9. What forms of human environmental modification are necessary to investigate the target social processes?
10. What evidence is available to calibrate and validate environmental fields and processes at the selected scales?
11. How should uncertainty in reconstructed environments propagate into social and demographic results?
12. What environmental diagnostics are required to distinguish environmental causes from demographic, technological and institutional mediation?

## 12. Proposed research sequence

The recommended sequence is:

1. Define the temporal and geographical scope of the first scientific questions.
2. Build an environmental ontology and causal dependency map covering geography, geology, hydrology, weather, climate, ecology and resources.
3. Establish a source and evidence catalogue, including palaeoenvironmental data and uncertainty.
4. Define candidate spatial representations and test their implications for movement, connectivity and resource access.
5. Specify environmental timescales and coupling to the model's social time step.
6. Identify the minimum ecological and resource processes needed to support the first research questions.
7. Specify disturbance and human environmental feedback as separate process families.
8. Define environmental diagnostics, validation targets and sensitivity experiments.
9. Only then propose model state, parameters, process mechanisms and implementation interfaces for owner decision.

## 13. Initial literature and methodological references

This is a starting bibliography, not an exhaustive review or endorsement of a single modelling approach.

1. “The archaeology of climate change: a blueprint for integrating environmental and cultural systems” (2025), *Nature Communications* 16, 5289. https://doi.org/10.1038/s41467-025-60450-9
2. Roberts, P. et al. (2024). “Uncovering the Multibiome Environmental and Earth System Legacies of Past Human Societies.” *Annual Review of Environment and Resources* 49:21–50. https://doi.org/10.1146/annurev-environ-112321-101257
3. “Past climate change effects on human evolution” (2024), *Nature Reviews Earth & Environment*. https://doi.org/10.1038/s43017-024-00584-4
4. “Climate effects on archaic human habitats and species successions” (2022), *Nature*. https://doi.org/10.1038/s41586-022-04600-9
5. “The history of climate and society: a review of the influence of climate change on the human past” (2022), *Environmental Research Letters*. https://doi.org/10.1088/1748-9326/ac8faa
6. Franklin, J. et al. (2015). “Paleodistribution modeling in archaeology and paleoanthropology.” *Quaternary Science Reviews* 110:1–14. https://doi.org/10.1016/j.quascirev.2014.12.015
7. Pérez, I. & Janssen, M. A. (2015). “The effect of spatial heterogeneity and mobility on the performance of social–ecological systems.” *Ecological Modelling*. https://doi.org/10.1016/j.ecolmodel.2014.10.014
8. Filatova, T. et al. (2013). “Spatial agent-based models for socio-ecological systems: Challenges and prospects.” *Environmental Modelling & Software*. https://doi.org/10.1016/j.envsoft.2013.03.017
9. Hamilton, M. J. et al. (2024). “Food storage, mobility, and the density-dependence of hunter-gatherer movement ecology.” *Journal of Archaeological Science: Reports*. https://doi.org/10.1016/j.jasrep.2024.104441
10. “Human transformation of past terrestrial ecosystems” (2025), *Nature Reviews Biodiversity*. https://doi.org/10.1038/s44358-025-00081-6

## 14. Status and decision boundary

This paper establishes a proposed scientific research framework only. It does not approve:

- a particular environmental ontology beyond the requirement to distinguish the domains described here;
- any spatial or temporal resolution;
- any climate, weather, hydrology, ecological or resource dataset;
- any environmental parameter values or distributions;
- any environmental transition, hazard, harvesting or regeneration mechanism;
- any human environmental modification mechanism;
- any software architecture or implementation.

The environmental foundation should be treated as a core scientific priority in V3.0.4. Owner decisions must follow a documented evidence review and explicit consideration of scale, uncertainty, interactions and validation. No scientific V3 provider or environmental implementation should be inferred from this scoping paper.


## 15. Detailed geography, geology, terrain and hydrology review

The first detailed component of this environmental programme is documented in [V3-SCI-GEO-001 — Geography, Geology, Terrain and Hydrology Review 001](V3_GEOGRAPHY_GEOLOGY_TERRAIN_HYDROLOGY_REVIEW_001.md). It develops the physical landscape and water-system scope, including landscape persistence and change, terrain and landform properties, geological substrate and soils, surface water and groundwater, landscape connectivity and movement, palaeogeographic reconstruction, candidate research questions, state diagnostics, representation alternatives, and evidence uncertainty.

This review reinforces that modern maps cannot automatically be treated as representations of past landscapes. Spatial data must be appropriate to the simulated period, and the uncertainty and provenance of reconstructions must remain explicit. No spatial representation, resolution, dataset, hydrological solver or movement-cost function is approved.


## 16. Environmental hazards and extreme events

The environmental foundation includes infrequent but consequential natural hazards and extreme events as a required capability for scientific investigation. The dedicated review is [V3-SCI-HAZ-001 — Environmental Hazards and Extreme Events Review 001](V3_ENVIRONMENTAL_HAZARDS_AND_EXTREME_EVENTS_REVIEW_001.md).

The review covers geological/geophysical, hydrological/oceanographic, meteorological/climatological and ecological/environmental hazards, including tsunamis, tropical cyclones (typhoons), floods, volcanic eruptions, earthquakes, landslides, droughts and wildfires. It distinguishes hazard occurrence and physical footprint from exposure, vulnerability, capacity, impacts and recovery, and explicitly considers compound and cascading events.

These events are infrequent relative to everyday environmental variation but can produce long-lived changes to landscapes, ecosystems, resources, populations and social organisation. Their representation must be spatially and temporally grounded and proportionate to the evidence and research question. No event frequency, magnitude distribution, hazard process model, impact function or implementation is approved.

# V3 Geography, Geology, Terrain and Hydrology — Scientific Review 001

**Project:** Social Dynamics Simulation  
**Document ID:** V3-SCI-GEO-001  
**Version:** 0.2 (environmental hazards and cascading landscape effects linked)  
**Status:** PROPOSED — evidence review and research framing only; no representation, resolution, data source, parameter or implementation approved  
**Branch:** `v3.0.4`  
**Date:** 27 December 2026  
**Related documents:** V3-SCI-ENV-001; V3-SCI-SCOPE-001; V3-SCI-SPEC-001

## 1. Purpose

This review develops the first detailed part of the foundational environmental programme: the physical landscape and water systems. It considers how geography, geology, terrain, soils, landforms and hydrology should be understood as connected but distinguishable components of the world in which populations live.

The purpose is not to select a GIS format or prescribe a software architecture. It is to identify the scientific state that may matter to the simulation, the processes that change it, the relationships that need to be represented, and the evidence and uncertainties that constrain reconstruction.

A modern digital elevation model or hydrographic map cannot automatically stand in for a past landscape. Landforms, coastlines, river channels, wetlands, groundwater levels, soils and sediment bodies may have changed since the period represented. The environmental state must therefore be appropriate to the simulated time and region, or its limitations must be explicit.

## 2. Core scientific distinction: spatial substrate and changing landscape

The physical landscape contains features with different degrees of persistence:

- **Relatively persistent at human timescales:** broad geological structure, major mountain ranges, bedrock distribution and many large-scale landforms.
- **Slowly changing:** soil development, erosion, sediment accumulation, valley incision, coastal evolution, river migration and long-term groundwater systems.
- **Potentially rapid or episodic:** floods, landslides, earthquakes, volcanic events, channel avulsion, storm-driven coastal change and local subsidence.
- **Seasonally or interannually variable:** river discharge, lake levels, wetlands, water-table depth, soil moisture, snow and ice, and the accessibility of routes and water sources.

These are not universal fixed categories: rates differ substantially between environments. The model should describe the relevant process and timescale rather than assign every landscape feature a single timeless status.

A useful scientific representation distinguishes (a) the underlying spatial structure, (b) current environmental state, and (c) processes and events that transform that state.

## 3. Geography and landform structure

Candidate geographic characteristics include:

- absolute position and spatial reference;
- elevation, slope, aspect and local relief;
- landform classes such as plains, plateaus, valleys, ridges, basins, escarpments and mountain systems;
- terrain roughness, ruggedness and local topographic variability;
- coastlines, islands, shorelines, estuaries and marine/terrestrial boundaries;
- natural corridors, passes, bottlenecks, barriers and landscape discontinuities;
- visibility and horizon structure where relevant to communication, navigation or territorial perception;
- distance and spatial relationships between locations, landforms, water and resource patches.

Terrain derivatives are not direct measures of human behaviour. Slope may affect movement effort, but actual movement also depends on substrate, vegetation, water, season, weather, knowledge, physical capability, technology, load and social purpose. Straight-line distance is not equivalent to travel distance, travel time or energetic cost.

Candidate analytical properties such as viewshed, least-cost path, catchment and site proximity should only be used when tied to a specific research question and supported by appropriate assumptions. Their availability as GIS operations is not sufficient justification.

## 4. Geology, substrate and soils

Geological and soil characteristics can influence water storage and drainage, vegetation, resource availability, shelter and construction materials, and the stability or productivity of particular locations.

Candidate variables include:

- bedrock and lithology;
- geological structure and faults;
- unconsolidated deposits, sediment type and thickness;
- alluvial, colluvial, aeolian, glacial and coastal deposits where relevant;
- soil type, depth, texture, structure, organic matter and fertility;
- permeability, drainage, water-holding capacity and erosion susceptibility;
- availability of stone, clay, minerals, salt and other geological materials.

Soils are dynamic products of parent material, climate, organisms, relief and time. They should not be treated as a simple permanent attribute of a grid cell. Soil maps also carry classification and sampling uncertainty; map categories do not necessarily imply uniform properties throughout an area.

The scientific scope should distinguish geological material availability from actual access, extraction, processing knowledge and social control. A deposit being present does not mean it is usable or accessible to a population.

## 5. Hydrology and water systems

Water is a foundational environmental system, not merely another resource stock. Hydrology connects atmospheric inputs, surface flows, groundwater, soils, wetlands, lakes, rivers, coastal systems and ecological productivity.

### 5.1 Surface water

Candidate components include:

- rivers, streams and drainage networks;
- lakes, ponds and seasonal water bodies;
- wetlands, marshes, swamps and floodplains;
- springs and seeps;
- estuaries, deltas, lagoons and coastal waters;
- snowpack, glaciers and seasonal meltwater where relevant.

Potentially important properties include location, extent, depth, flow direction, discharge, seasonality, permanence, variability, water quality, accessibility and navigability. A mapped river line alone does not establish whether water was available, safe, fordable, navigable or seasonally reliable.

### 5.2 Groundwater

Candidate components include:

- aquifers and aquitards;
- water-table depth and seasonal fluctuation;
- groundwater recharge and discharge;
- springs and seepage zones;
- interaction between groundwater and rivers, lakes and wetlands;
- groundwater salinity and quality where relevant.

Groundwater may be important even where it is not directly visible at the surface. Its availability may be inferred from geological, geomorphological, soil, biological, archaeological and sedimentary evidence. Reconstruction should not assume that modern groundwater conditions describe the past.

### 5.3 Hydrological processes

Candidate processes include precipitation infiltration, runoff, evapotranspiration, groundwater recharge, river routing, floodplain inundation, storage, drainage, erosion, sediment transport and seasonal drying. The appropriate level of process detail remains an open question.

A first social simulation may not need a full physically based hydrological solver. It may, however, need empirically grounded representations of water-source location, reliability, seasonality, accessibility and disturbance, depending on the research question.

### 5.4 Water as resource, habitat and route

Water has several simultaneous roles:
- direct consumption and health;
- support for vegetation and animal populations;
- habitat and food production;
- movement corridors and transport routes;
- barriers and crossing points;
- settlement opportunities and constraints;
- exposure to floods, droughts and water-borne hazards.

These roles can conflict. A river may provide a corridor and resources while also imposing crossing costs or flood risk. Water availability should therefore not be represented only as distance to the nearest river.

## 6. Landscape connectivity and movement

The landscape shapes movement through a combination of distance, terrain, substrate, hydrology, vegetation, weather, season and the capabilities and knowledge of the moving population.

The scientific specification should distinguish:
- geometric distance;
- feasible route;
- travel time;
- energetic or effort cost;
- seasonal accessibility;
- risk and exposure;
- load- and group-dependent movement constraints;
- route knowledge and uncertainty;
- access permissions or social constraints, which are not physical geography.

Movement costs may differ by individual condition, age, mobility, carried load, group composition, technology, purpose and environmental conditions. The same route may be passable in one season and difficult or impassable in another. A single universal terrain-cost surface would risk embedding unexamined behavioural assumptions.

Landscape connectivity also has more than one meaning. Physical connectivity between habitat or resource patches is not identical to social connectivity between groups, nor to the ability of a particular population to travel between those patches.

## 7. Landscape change and palaeogeographic reconstruction

The environmental state should be time-indexed where relevant. Important changes include:

- river migration, channel incision and avulsion;
- floodplain and delta development;
- lake-level and wetland expansion or contraction;
- coastal change and sea-level variation;
- erosion, deposition and slope failure;
- glacial advance and retreat;
- tectonic uplift, subsidence and earthquake-related change;
- volcanic deposition and landscape disruption;
- soil formation, degradation and sediment redistribution;
- human modification through burning, vegetation clearance, construction, extraction and water management.

Reconstruction may require combining geological maps, geomorphological mapping, sediment cores, soil profiles, palaeochannels, pollen, microfossils, archaeological evidence, historical records and numerical models. No single proxy or map is likely to reconstruct every component with equal reliability.

Palaeogeographic products are often thematic and time-sliced, and the evidence supporting a complete landscape surface may be uneven. Uncertainty should be retained rather than hidden by presenting a visually complete map as if every cell were equally known.

## 8. Candidate causal pathways relevant to social organisation

The landscape and hydrology may influence social processes through pathways such as:

1. Terrain and drainage influence the location, reliability and accessibility of water and habitats.
2. River systems and coastlines can connect places, create barriers, concentrate resources or produce hazards.
3. Topography and substrate influence travel costs and the distribution of ecological zones.
4. Groundwater and surface-water dynamics influence seasonal resource reliability and potential settlement locations.
5. Flooding, drought and channel change can alter resource fields and movement routes.
6. Geological and soil differences influence vegetation and resource productivity, but these effects are mediated by climate and ecology.
7. Landscape fragmentation or connectivity can alter contact opportunities and the feasible spatial range of populations.
8. Human activity can modify vegetation, soils, drainage, erosion and water access, changing future environmental conditions.

These are hypotheses about possible mechanisms, not deterministic predictions. The same geographic feature may produce different consequences under different climates, ecological conditions, technologies, demographic conditions and social arrangements.

## 9. Candidate research questions and hypotheses

The following are proposed, non-directional questions for investigation:

- **GEO-H01 — Terrain and movement:** How do terrain form, slope, substrate and route structure jointly affect feasible movement, travel cost and mobility patterns?
- **GEO-H02 — Water reliability:** How do surface-water and groundwater reliability, seasonality and accessibility relate to population distribution, residential mobility and settlement persistence?
- **GEO-H03 — Landscape connectivity:** How do corridors, barriers, river systems and coastal configurations affect movement opportunities and contact networks?
- **GEO-H04 — Landscape change:** How do changes in river channels, coastlines, wetlands and landforms alter resource access and social organisation over time?
- **GEO-H05 — Spatial heterogeneity:** How do patch size, topographic diversity and the spatial arrangement of habitats and resources relate to aggregation, dispersal, group continuity and interaction?
- **GEO-H06 — Environmental reconstruction uncertainty:** How sensitive are inferred social patterns to uncertainty in terrain, palaeohydrology, shoreline and landscape reconstruction?
- **GEO-H07 — Human landscape modification:** Under what environmental, demographic, technological and social conditions do human activities measurably modify soils, vegetation, drainage or resource availability, and how do these changes feed back into social systems?

No direction of effect is assumed. These hypotheses require refinement and evidence review before selection for B9 or implementation.

## 10. Candidate environmental state and diagnostics

Potential state variables and diagnostics to investigate include:

- terrain elevation, slope, aspect, ruggedness and landform class;
- geology, substrate and soil properties;
- surface-water locations, extent, flow, permanence and seasonality;
- groundwater availability and water-table depth where evidence permits;
- floodplain and wetland extent, inundation and seasonal access;
- route feasibility, travel cost and seasonal connectivity;
- coastline, river-channel and lake/wetland changes;
- environmental reconstruction confidence and provenance;
- rates of erosion, deposition, channel change and other relevant landscape processes;
- human-caused changes to environmental state.

These are candidate data requirements, not an approved state schema. The eventual representation may use static layers, time-indexed fields, network structures, process models or combinations of them.

## 11. Representation and resolution options — unresolved

Possible spatial representations include:
- regular raster grids;
- irregular polygons or landscape patches;
- river and route networks;
- continuous coordinate space with spatially indexed environmental fields;
- nested or hybrid representations combining these approaches.

Each has trade-offs. Raster grids facilitate field-based calculations but can impose artificial boundaries and resolution effects. Networks represent connectivity well but may omit off-network movement and local terrain. Irregular patches can represent landscape units but require defensible delineation. Continuous space avoids some grid artefacts but requires explicit spatial indexing and sampling choices.

A hybrid representation may eventually be appropriate, but this is not yet a decision. Any proposal must be evaluated against the research questions, evidence resolution, computational cost, and the need to represent movement, local resources and large-scale environmental gradients.

The model must not assume that the social entities themselves are identical to environmental cells or patches. Individual, household, camp and group locations remain distinct social attributes; environmental units are part of a separate spatial substrate.

## 12. Evidence and uncertainty requirements

Evidence sources may include:
- geological and geomorphological maps;
- digital elevation and bathymetric models;
- soil and sediment maps;
- river, lake, wetland and groundwater records;
- sediment cores and palaeochannel mapping;
- sea-level and shoreline reconstructions;
- archaeological and geoarchaeological records;
- pollen, phytolith, diatom, microfossil and other environmental proxies;
- remote sensing and modern field observations;
- numerical hydrological and landscape-evolution models.

For each dataset or reconstruction, record geographic coverage, temporal applicability, spatial and temporal resolution, dating uncertainty, measurement or proxy uncertainty, transformation/downscaling, known biases and intended use. Modern observations can help understand processes but cannot automatically be substituted for past environmental states.

Where evidence is incomplete, the model should use explicit uncertainty ranges or alternative plausible scenarios. False precision should be avoided. Sensitivity analysis should assess whether the model's social conclusions depend on uncertain landscape assumptions.

## 13. Recommended research sequence

1. Define the historical and geographical scope of the initial scientific experiments.
2. Review palaeogeographic and geoarchaeological evidence relevant to that scope.
3. Establish a candidate physical-landscape ontology covering terrain, geology, substrate, soils and landforms.
4. Establish a candidate hydrological ontology covering surface water, groundwater, seasonality, quality, reliability and hazards.
5. Map causal relationships between terrain, geology, soils, hydrology, climate and ecology.
6. Identify which landscape properties are sufficiently supported to be reconstructed and which require scenario assumptions.
7. Compare raster, patch, network, continuous and hybrid spatial representations against scientific use cases.
8. Define spatial and temporal resolution candidates, uncertainty treatment and validation targets.
9. Specify the environmental queries needed by later population and social processes.
10. Present explicit alternatives and trade-offs for owner decision before any implementation.

## 14. Initial references

1. Howey, M.C.L. & Brouwer Burg, M. (2017). “Assessing the state of archaeological GIS research: Unbinding analyses of past landscapes.” *Journal of Archaeological Science* 84. https://doi.org/10.1016/j.jas.2017.05.002
2. Sjölander, M. (2022). “Non-Spatial Data and Modelling Multiscale Systems in Archaeology.” *Open Archaeology* 8(1):578–593. https://doi.org/10.1515/opar-2022-0250
3. Franklin, J. et al. (2015). “Paleodistribution modeling in archaeology and paleoanthropology.” *Quaternary Science Reviews* 110:1–14. https://doi.org/10.1016/j.quascirev.2014.12.015
4. Attal, M. et al. (2018). “Developing, choosing and using landscape evolution models to inform field-based landscape reconstruction studies.” *Earth Surface Processes and Landforms*. https://doi.org/10.1002/esp.4162
5. Verhagen, P. (2017). “Spatial Analysis in Archaeology: Moving into New Territories.” In *Digital Geoarchaeology*. https://doi.org/10.1007/978-3-319-25316-9_2
6. Pierik, H.J. & Cohen, K.M. (2020). “The use of geological, geomorphological and soil mapping products in palaeolandscape reconstructions for the Netherlands.” *Netherlands Journal of Geosciences* 99, e9. https://doi.org/10.1017/njg.2020.8
7. Chaulagain, L. et al. (2026). “Reconstructing phreatic palaeogroundwater levels: A methodological review.” *Earth-Science Reviews*, article 105712. https://doi.org/10.1016/j.earscirev.2026.105712

This bibliography is an initial selection. The hydrology and groundwater evidence base requires further specialist review, and the references do not imply that a single reconstruction method is appropriate across all environments.

## 15. Status and decision boundary

This review is proposed scientific material only. It does not approve a geographic region, historical period, spatial topology, grid size, terrain-cost function, hydrological solver, palaeolandscape dataset, water-access rule, parameter value, environmental state schema or implementation.

The next research stage should deepen the evidence review and compare representation alternatives against defined scientific questions. Any eventual decision should state what is empirically supported, what is simplified, what remains uncertain and how those uncertainties will be tested.


## 16. Extreme events and landscape transformation

The physical landscape and hydrological systems reviewed here are also the medium through which many rare, high-impact events propagate. V3-SCI-HAZ-001, “Environmental Hazards and Extreme Events Review 001”, sets out the broader event framework and candidate hazard families.

For geography, geology, terrain and hydrology, the principal connections include:
- tsunami generation and coastal inundation mediated by bathymetry, shoreline geometry, elevation and local topography;
- tropical cyclone rainfall, storm surge, waves and wind interacting with catchments, floodplains, coastlines and slope stability;
- river floods and flash floods changing inundation, erosion, sediment deposition, channel form and access;
- volcanic events producing ashfall, lava, pyroclastic flows, lahars and longer-term changes to soils, drainage and landforms;
- earthquakes and slope failures changing terrain, drainage and route connectivity.

These processes can transform the environmental substrate and thereby alter subsequent resource distribution, mobility and exposure. Their event-specific occurrence, footprints and consequences must be distinguished; a generic shock to a landscape variable is not a substitute for hazard-specific causal pathways. No physical solver, event rate or impact function is approved.

# V3 Landscape Erosion, Sediment Connectivity and Coastal Change — Readiness Note

**Document ID:** V3-SCI-LAND-EROSION-001  
**Version:** 0.1  
**Status:** ARCHITECTURAL READINESS ONLY — NOT AN IMPLEMENTATION REQUIREMENT  
**Date:** 29 December 2026

## 1. Purpose and scope

Record landscape and coastal processes that may create important long-range knock-on effects, while keeping them outside the current V3 implementation scope. The design objective is to make later implementation possible through additive environmental processes and explicit data contracts, without coupling erosion, rivers, coastlines, ecology and human activity into one monolithic model.

This note does not authorise implementation of soil erosion, coastal erosion, vegetation removal, coral-reef impacts or fisheries impacts in the current work increment.

## 2. Keep distinct processes distinct

### 2.1 Terrestrial soil erosion

Potential drivers include rainfall impact, surface runoff and concentrated flow, slope/terrain, soil texture and cohesion, soil moisture, vegetation/root cover, land-cover change, fire, cultivation, grazing, construction and other disturbance.

Potential outputs include:
- detachment and transport of soil/sediment;
- changes in soil depth and local surface elevation;
- changes in soil properties, infiltration and water-holding capacity;
- sediment delivery to channels, temporary hillslope/storage deposits and downstream environments.

Erosion should not be represented as simply a multiplier on runoff. It is a material-transfer process with source areas, transport pathways, deposition and storage.

### 2.2 River sediment transport and deposition

Sediment mobilised on land may be retained on hillslopes or floodplains, enter channels, move downstream, deposit, or be remobilised. Later river-process work may need sediment load/concentration, transport capacity, channel/floodplain deposition and sediment budgets. These are separate from the existing water-volume accounting and should not be implied by it.

### 2.3 Coastal geomorphic change

Coastal erosion and shoreline change are related to, but not identical with, terrestrial soil erosion. Relevant drivers can include wave and storm energy, currents, tides, sea level, coastal geology and sediment supply, including sediment delivered by rivers. Outputs may include shoreline position, beach/delta sediment stores, nearshore seabed change and turbidity/sedimentation exposure.

### 2.4 Coastal vegetation loss

Removal or degradation of mangroves, saltmarsh, seagrass, dune vegetation or other locally relevant coastal vegetation is a distinct driver/pathway, not merely another name for soil erosion. Depending on ecosystem and setting, vegetation can stabilise sediment, attenuate waves/currents, trap sediment and support habitat. Its loss can alter shoreline vulnerability and nearshore conditions. The relevant mechanisms and parameterisation must remain habitat- and geography-dependent; do not assume all coastal vegetation performs the same function.

### 2.5 Ecological and human consequences

Sediment plumes and deposition can affect coral reefs and other benthic habitats through turbidity, light reduction, smothering and habitat alteration, depending on exposure and sensitivity. These ecological changes may then affect fish habitat, recruitment, abundance and fishing opportunities. The model should represent these as explicit downstream links with appropriate ecological and social processes, not as a direct universal conversion from erosion volume to fishery decline.

## 3. Future modular architecture

When these processes are prioritised, prefer additive process modules over changes to the core scheduler, geography representation or existing water accounting.

Potential future contracts:

1. **Landscape-change process:** consumes terrain, soil properties/moisture, rainfall/runoff, vegetation/land-cover and disturbance inputs; emits soil detachment, sediment fluxes, deposition and any supported soil-depth/elevation changes.
2. **Sediment-routing interface:** transfers sediment between spatial cells and landscape stores, channels, floodplains, deltas and coastal receiving areas, with explicit source, destination, units and time interval.
3. **River sediment process:** consumes sediment delivered to reaches and river flow state; emits downstream sediment export, deposition/storage and remobilisation.
4. **Coastal-change process:** consumes coastal terrain/bathymetry where available, wave/current/tidal forcing and sediment supply; emits changes to shoreline/coastal sediment stores and nearshore exposure fields.
5. **Coastal-vegetation process:** represents vegetation extent/condition and its locally parameterised effects on sediment retention, substrate stability and hydrodynamic attenuation. It should be independently changeable by ecological succession, disturbance and human activity.
6. **Receptor/ecosystem processes:** coral reef and other habitat response should consume spatially and temporally explicit exposure (e.g. turbidity/sedimentation) plus habitat sensitivity/state. Fisheries should respond through ecological population/habitat and human access/effort processes, not be hard-wired into the erosion module.

These are conceptual interfaces, not settled class names or detailed APIs.

## 4. Cross-cutting design requirements

- Reuse the common spatial representation and coordinate/reference metadata; avoid separate incompatible grids for each process.
- Keep water, sediment, soil, vegetation, geomorphology and ecological state as distinct typed quantities and stores.
- Give every flux explicit units, source, destination, interval and sign convention.
- Preserve mass/volume budgets for sediment as well as the existing water budget; identify unresolved/unassigned flux rather than silently discarding it.
- Allow process activation and scenario inputs to be optional so scenarios without these processes remain valid.
- Support different spatial and temporal resolutions through explicit aggregation/exchange boundaries rather than assuming every process runs at every scheduler tick.
- Make terrain/elevation changes versioned state updates with provenance; avoid silently mutating the base terrain input.
- Keep natural drivers and human drivers distinguishable, including vegetation removal and land-use change.
- Record uncertainty, parameter provenance and spatial coverage. Do not present illustrative relationships as calibrated predictions.
- Ensure downstream modules can be added without requiring the current rainfall–runoff–river–floodplain process to know about coral reefs or fisheries.

## 5. Dependencies and staged implementation

A plausible dependency chain, to be revisited when prioritised:

soil moisture and infiltration → hillslope runoff/erosion → sediment delivery and storage → river sediment transport/deposition → coastal sediment supply and shoreline change → nearshore exposure → habitat response → fisheries and human livelihood effects.

Coastal vegetation can influence coastal stability, sediment trapping and habitat pathways, and may also be affected by human activity. It should connect through explicit vegetation and coastal-process interfaces rather than being hidden inside a generic erosion coefficient.

This sequence is not a commitment to implement every stage in order. A future use case may justify a narrower subset.

## 6. Current V3 boundary

For the current V3 work:
- do not implement soil erosion or sediment transport;
- do not implement coastal erosion or shoreline evolution;
- do not implement coastal vegetation dynamics or removal;
- do not implement coral reef response or fisheries consequences;
- do preserve modular process registration, common spatial/state contracts, explicit flux accounting, optional process activation and versioned terrain inputs as the architectural direction.

Current rainfall–runoff–river–floodplain work remains a simplified water-storage/accounting prototype. It does not currently imply sediment transport, soil loss, coastal change or ecological impact.

## 7. Review trigger

Revisit this note when the project prioritises erosion, land-cover/vegetation change, sediment budgets, coastal hazards, reef ecology or fisheries. Before implementation, define a specific scenario and spatial/temporal scale, identify defensible data and parameter sources, and specify conservation and validation tests.

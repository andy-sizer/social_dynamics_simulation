# Geography, Terrain and Water — Design Note

**Original discussion date:** 20 December 2026  
**Status:** Provisional design direction; no implementation or version allocation approved.

## Principle

Geography should create opportunities and constraints, not dictate social outcomes. It is a causal environment influencing resources, movement, settlement and interaction.

## Initial design considerations

- **Terrain/ecological zones:** desert, forest, mountain, plains, wetlands and other relevant environments. Avoid assuming one categorical terrain label captures all ecological properties.
- **Rivers:** consider connected, directional water systems with size, flow, seasonality, navigability, crossings and flood risk. Rivers may provide water, food and transport, attract settlement, and also impede movement.
- **Lakes and seas:** represent large water bodies as spatial features with shorelines, access points and possible barriers or transport routes. They may shape food resources, settlement, isolation and exchange.
- **Mountains:** consider elevation, passes, slope, movement costs, ecological variation and barriers to interaction.
- **Forests and deserts:** consider resource opportunities, water availability, movement costs, settlement viability and environmental variability.
- **Interactions:** terrain and hydrology may affect resource distributions, mobility, settlement choices, hazards and contact between groups. Effects should be parameterised and experimentally testable.

## Versioning question

The geography foundation should not be pulled into a release as an unplanned model change. Whether a bounded spatial experiment belongs in an incremental V2 stage or a later architectural milestone remains open.

## Open design questions

1. What spatial representation is appropriate: grid, network, continuous coordinates, or hybrid?
2. How should rivers, lakes and seas relate to terrain cells or regions?
3. Which geographical effects belong in the first implementation, and which should be deferred?
4. Should a bounded geography experiment precede a broader spatial foundation?

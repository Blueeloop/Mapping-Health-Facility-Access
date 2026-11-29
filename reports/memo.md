# Mapping Health Facility Access

## Question

Which states and LGAs have the fewest functional health facilities per 10,000 people, and where are the largest access gaps?

## Short answer

Mapped health facility density is highly uneven. Rivers, Kano and Borno have the lowest state-level density, while Taraba, Cross River and Benue have the highest. Within LGAs, Gubio and Mobbar in Borno and Obio/Akpor in Rivers have the lowest mapped facility density among LGAs with at least 50,000 residents.

## What was built

Health facility points from GRID3 were spatially joined to geoBoundaries LGAs. WorldPop 2024 population counts were summed by LGA, then converted into facilities per 10,000 people and population per facility. LGA results were aggregated to state level, and LGAs were ranked after excluding areas below 50,000 residents.

## Key findings

- GRID3 contains 70,235 facility records; 58,529 have usable coordinates.
- 58,525 of those points fall inside an LGA boundary; 4 fall outside.
- Only 24,132 mapped facilities are explicitly recorded as functional. Many others are `Unknown`, so the analysis reports mapped facilities as the primary measure.
- The modelled 2024 population is 230.2 million.
- National mapped facility density is 2.54 facilities per 10,000 people, or about 3,934 people per facility.
- The lowest state values are Rivers at 1.21, Kano at 1.23 and Borno at 1.23 facilities per 10,000.
- The highest state values are Taraba at 5.15, Cross River at 4.18 and Benue at 4.14.

## LGA access gaps

Among 757 LGAs with at least 50,000 residents:

- Gubio, Borno: 0.35 facilities per 10,000.
- Mobbar, Borno: 0.36 facilities per 10,000.
- Obio/Akpor, Rivers: 0.43 facilities per 10,000.

At the other end:

- Aba North, Abia: 16.41 facilities per 10,000.
- Ibadan North East, Oyo: 13.71 facilities per 10,000.
- Edati, Niger: 13.38 facilities per 10,000.

## Interpretation

The results show where mapped facility supply is thin relative to modelled population. They do not show whether facilities are open, staffed, equipped or physically reachable. The clearest gaps are in LGAs where high population and low mapped facility counts coincide, especially in parts of Borno and Rivers.

## Limitations

- GRID3 is non-exhaustive and non-validated.
- Registered is not the same as functional; the functional field is incomplete.
- WorldPop R2025A is an alpha product and may be revised.
- The 1 km raster is suitable for LGA and state comparisons, not small-area precision.
- geoBoundaries LGAs and GRID3 facility attributes may use different names; this analysis joins on geometry.
- The analysis measures mapped supply relative to population, not actual travel time, quality or service use.

## Sources

- Center for Integrated Earth System Information (CIESIN), Columbia University. GRID3 NGA - Health Facilities v4.0.
- geoBoundaries, William & Mary geoLab. Nigeria ADM1 and ADM2 boundaries.
- WorldPop. Nigeria Spatial Distribution of Population, 2015-2030, R2025A v1, 2024 1 km constrained counts.

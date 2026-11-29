/# Mapping Health Facility Access

## Question

Which states and LGAs have the fewest functional health facilities per 10,000 people, and where are the largest access gaps?

## Data

- GRID3 Nigeria health facility points.
- WorldPop or HDX population rasters.
- Nigeria administrative boundaries.

## Build

- Spatial join facilities to boundaries.
- Compute population per facility.
- Create a choropleth by state.
- Produce a top/bottom-10 table.

## Watch out

- “Registered” is not the same as “functional.”
- Population raster resolution matters.
- Check coordinate errors.

# Data notes

## Sources

### Health facilities

- Dataset: GRID3 NGA - Health Facilities v4.0.
- Publisher: Center for Integrated Earth System Information (CIESIN), Columbia University.
- Page: https://data.humdata.org/dataset/8fc250b2-5805-4f7a-8818-031efab5b36c
- File: `grid3_health_facilities_v4.gpkg`.
- Coverage: all 36 states and the FCT.
- Version: v4.0, published October 2026.
- License: CC BY 4.0.

The dataset includes operational health facility points, but it is a non-exhaustive and non-validated geographic representation. Some records have no latitude or longitude.

### Administrative boundaries

- Dataset: geoBoundaries Nigeria ADM2.
- Publisher: geoBoundaries, William & Mary geoLab.
- Page: https://data.humdata.org/dataset/geoboundaries-admin-boundaries-for-nigeria
- LGA file: `nigeria_adm2.geojson`.
- State file: `nigeria_adm1.geojson`.
- Coverage: 774 Local Government Areas and 36 states plus the FCT.
- Boundary source: GRID3.
- Year represented: 2022.
- License: CC BY 4.0.

ADM2 boundaries are used as the LGA level. The ADM2 file has no parent-state column, so LGAs are assigned to states by a spatial join with the ADM1 layer.

### Population

- Dataset: Nigeria - Spatial Distribution of Population, 2015-2030.
- Publisher: WorldPop.
- Page: https://data.humdata.org/dataset/worldpop-population-counts-2015-2030-nga
- File: `nga_pop_2024_cn_1km.tif`.
- Year: 2024.
- Resolution: 1 km, 30 arc seconds.
- Projection: WGS84.
- Units: estimated people per pixel.
- Type: constrained population counts, R2025A v1.
- License: CC BY 4.0.

The 1 km raster is used to keep the analysis reproducible and lightweight. It is suitable for LGA and state comparisons, but not for very small areas.

## Definitions

- **Mapped facilities:** all GRID3 points with valid latitude and longitude.
- **Functional facilities:** points where `functional` equals `Functional`.
- **Population per facility:** estimated 2024 population divided by mapped facilities.
- **Facilities per 10,000 people:** facility count divided by estimated population, multiplied by 10,000.
- **Access gap:** LGAs or states with low facilities per 10,000 and high population per facility.

## Processing rules

1. Keep only health facility rows with valid coordinates.
2. Reproject all layers to WGS84 if needed.
3. Spatially join facility points to ADM2 polygons using point-in-polygon.
4. Exclude points that fall outside any LGA polygon from LGA totals.
5. Rasterize LGA polygons and sum WorldPop pixels by LGA.
6. Aggregate LGA results to state level.
7. Rank LGAs and states by facilities per 10,000 people.
8. Show both all mapped facilities and functional facilities where possible.

## Watch-outs

- Registered is not the same as functional. The `functional` field is incomplete.
- GRID3 is non-exhaustive and non-validated; counts are mapped facilities, not official totals.
- WorldPop R2025A is an alpha product and may be revised.
- Population raster resolution affects small-area estimates.
- Some facility coordinates may be wrong or outside their attributed LGA.
- LGA names may differ between GRID3 facilities and geoBoundaries; the analysis joins on geometry.
- State and LGA comparisons describe mapped supply relative to modelled population, not physical access or service quality.

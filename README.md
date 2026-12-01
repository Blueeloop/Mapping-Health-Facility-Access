# Mapping Health Facility Access

This project maps where mapped health facility supply is thin relative to population across Nigeria. It combines GRID3 health facility points, geoBoundaries administrative boundaries and WorldPop population estimates to produce state and LGA access metrics, choropleths, ranked tables and a short access memo.

## Dashboard

The dashboard brings the main signals into one view: state and LGA facility density, population per facility, and the top/bottom 10 LGAs.

[Open the live dashboard](https://blueeloop.github.io/Mapping-Health-Facility-Access/)

![State facility density](reports/figures/state_facilities_per_10k.png)

## Research question

Which states and LGAs have the fewest functional health facilities per 10,000 people, and where are the largest access gaps?

## Why this matters

Health facility supply alone does not measure access, but it shows where mapped services are sparse relative to population. Comparing facility points with population estimates helps identify places where more people depend on fewer mapped facilities.

## Data and scope

The analysis uses:

- GRID3 NGA Health Facilities v4.0 for facility points.
- geoBoundaries Nigeria ADM1 and ADM2 for state and LGA boundaries.
- WorldPop Nigeria 2024 constrained population counts at 1 km resolution.

Raw spatial files are downloaded by `src/fetch_data.py` and excluded from version control.

## Indicators

- **Mapped facilities:** GRID3 points with valid coordinates.
- **Functional facilities:** points where the `functional` field equals `Functional`.
- **Facilities per 10,000 people:** mapped facilities divided by modelled population, multiplied by 10,000.
- **Population per facility:** modelled population divided by mapped facilities.
- **Access gap:** LGAs or states with low facility density and high population per facility.

The primary measure is mapped facility density because the functional field is incomplete. Functional counts are shown where available, but most unclassified records are recorded as `Unknown`.

## Approach

1. Downloaded GRID3 facility points, geoBoundaries state and LGA boundaries, and WorldPop population rasters.
2. Filtered facility records to those with usable coordinates.
3. Spatially joined facility points to LGA polygons.
4. Summed WorldPop pixels by LGA using rasterized boundaries.
5. Aggregated LGA metrics to state level.
6. Ranked LGAs with at least 50,000 residents.
7. Built choropleths, top/bottom 10 charts and a one-page dashboard.
8. Wrote a short access memo focused on the largest gaps.

## Headline findings

- GRID3 contains 70,235 facility records; 58,529 have usable coordinates.
- 58,525 mapped facilities fall inside an LGA boundary; 4 fall outside.
- Only 24,132 mapped facilities are explicitly recorded as functional.
- The modelled 2024 population is 230.2 million.
- National mapped facility density is 2.54 facilities per 10,000 people.
- The lowest state values are Rivers at 1.21, Kano at 1.23 and Borno at 1.23.
- The highest state values are Taraba at 5.15, Cross River at 4.18 and Benue at 4.14.

## Access gaps

Among 757 LGAs with at least 50,000 residents, the lowest mapped facility density is in Gubio, Borno at 0.35, Mobbar, Borno at 0.36 and Obio/Akpor, Rivers at 0.43 facilities per 10,000 people.

The highest values are in Aba North, Abia at 16.41, Ibadan North East, Oyo at 13.71 and Edati, Niger at 13.38.

Read the [access memo](reports/memo.md) for the full interpretation.

## Visual highlights

![LGA facility density](reports/figures/lga_facilities_per_10k.png)

LGA-level density shows wider variation than the state map.

The scatterplot separates population size from mapped facility density.

![LGA population versus facility density](reports/figures/lga_access_scatter.png)

![Lowest-density LGAs](reports/figures/lga_bottom10.png)

The lowest-density LGAs are concentrated in areas with high population relative to mapped facility counts.

![Highest-density LGAs](reports/figures/lga_top10.png)

The highest-density LGAs are much smaller or have more mapped facilities relative to population.

![Population per facility](reports/figures/state_population_per_facility.png)

Population per facility gives the same gap from the opposite direction: more people sharing each mapped facility.

## Tech stack

- **Python:** data download, spatial join, raster zonal sums and figure generation.
- **geopandas:** spatial joins, boundary processing and choropleths.
- **rasterio:** reading and aggregating WorldPop raster counts.
- **pandas:** metric tables and rankings.
- **matplotlib:** maps and ranked charts.
- **HTML:** dashboard structure and content.
- **CSS:** responsive dashboard layout.

View the [analysis scripts](src/), [data notes](notes/data_notes.md) and [dashboard source](dashboard/).

## Repository structure

```text
Mapping-Health-Facility-Access/
├── README.md
├── requirements.txt
├── .gitattributes
├── .gitignore
├── data/
│   ├── raw/
│   │   ├── grid3_health_facilities_v4.gpkg
│   │   ├── grid3_health_facilities_v4_release_notes.pdf
│   │   ├── nigeria_adm1.geojson
│   │   ├── nigeria_adm2.geojson
│   │   └── nga_pop_2024_cn_1km.tif
│   └── processed/
│       ├── facility_summary.csv
│       ├── lga_access.csv
│       ├── lga_access.geojson
│       ├── lga_extremes.csv
│       └── state_access.csv
├── src/
│   ├── fetch_data.py
│   ├── build_access.py
│   ├── generate_figures.py
│   └── build_dashboard.py
├── dashboard/
│   ├── index.html
│   ├── dashboard.css
│   └── *.png
├── docs/
│   ├── index.html
│   ├── dashboard.html
│   ├── dashboard.css
│   └── *.png
├── reports/
│   ├── memo.md
│   └── figures/
│       ├── state_facilities_per_10k.png
│       ├── lga_facilities_per_10k.png
│       ├── lga_bottom10.png
│       ├── lga_top10.png
│       ├── lga_access_scatter.png
│       └── state_population_per_facility.png
└── notes/
    └── data_notes.md
```

## Reproducing the analysis

```powershell
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

py -3 src/fetch_data.py
py -3 src/build_access.py
py -3 src/generate_figures.py
py -3 src/build_dashboard.py
```

## Limitations

- GRID3 is non-exhaustive and non-validated.
- Registered is not the same as functional; the functional field is incomplete.
- WorldPop R2025A is an alpha product and may be revised.
- The 1 km raster is suitable for LGA and state comparisons, not small-area precision.
- Facility points may be missing, duplicated or incorrectly located.
- LGA names differ across sources; this analysis joins on geometry.
- Results measure mapped supply relative to population, not travel time, service quality or actual use.

## Sources

- [GRID3 NGA Health Facilities v4.0](https://data.humdata.org/dataset/8fc250b2-5805-4f7a-8818-031efab5b36c)
- [geoBoundaries Nigeria Administrative Boundaries](https://data.humdata.org/dataset/geoboundaries-admin-boundaries-for-nigeria)
- [WorldPop Nigeria Population Counts 2015-2030](https://data.humdata.org/dataset/worldpop-population-counts-2015-2030-nga)

Source definitions and handling rules are documented in the [data notes](notes/data_notes.md).

## Processed data dictionary

All processed files are in `data/processed/`.

- `lga_access.csv` (774 rows): one row per LGA, keyed by `lga` and `state`. Metrics are `population_2024`, `facilities_all`, `facilities_functional`, `facilities_per_10k_all`, `facilities_per_10k_functional`, `population_per_facility_all` and `population_per_facility_functional`.
- `state_access.csv` (37 rows): the same metrics aggregated to state level, plus `lga_count`.
- `facility_summary.csv` (15 rows): raw GRID3 counts by `facility_level` and `functional`.
- `lga_extremes.csv` (30 rows): the top and bottom 10 LGAs, with `rank_group` set to `bottom_10_facilities_per_10k` or `top_10_facilities_per_10k`.
- `lga_access.geojson`: the geometry-enabled copy of `lga_access.csv` used for the LGA choropleth.

Fields ending in `_functional` depend on the incomplete functional-status field in the source data. Read them with the caveat in `notes/data_notes.md`.

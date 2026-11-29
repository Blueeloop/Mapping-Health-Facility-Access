from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio import features

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
MIN_POPULATION = 50_000


def assign_states(lgas: gpd.GeoDataFrame, states: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    joined = gpd.sjoin(
        lgas[["lga", "geometry"]],
        states[["state", "geometry"]],
        how="left",
        predicate="within",
    )
    state_map = joined.groupby(joined.index)["state"].first()
    lgas["state"] = state_map

    missing = lgas["state"].isna()
    if missing.any():
        nearest = gpd.sjoin_nearest(
            lgas.loc[missing, ["lga", "geometry"]].to_crs("EPSG:3857"),
            states[["state", "geometry"]].to_crs("EPSG:3857"),
            how="left",
        )
        lgas.loc[missing, "state"] = nearest.groupby(nearest.index)["state"].first()
    return lgas


def population_by_lga(lgas: gpd.GeoDataFrame, raster_path: Path) -> np.ndarray:
    with rasterio.open(raster_path) as src:
        raster = src.read(1)
        raster = np.where(raster == src.nodata, 0, raster)
        geometries = lgas.to_crs(src.crs).geometry
        shapes = [(geometry, index + 1) for index, geometry in enumerate(geometries)]
        labels = features.rasterize(
            shapes,
            out_shape=raster.shape,
            transform=src.transform,
            fill=0,
            all_touched=True,
            dtype="int32",
        )
        totals = np.bincount(labels.ravel(), weights=raster.ravel(), minlength=len(geometries) + 1)
    return totals[1:]


def add_rates(frame: pd.DataFrame, population_col: str) -> pd.DataFrame:
    frame["facilities_per_10k_all"] = frame["facilities_all"] / frame[population_col] * 10_000
    frame["facilities_per_10k_functional"] = frame["facilities_functional"] / frame[population_col] * 10_000
    frame["population_per_facility_all"] = frame[population_col] / frame["facilities_all"]
    frame["population_per_facility_functional"] = frame[population_col] / frame["facilities_functional"]
    return frame


def main() -> None:
    PROCESSED.mkdir(parents=True, exist_ok=True)

    lgas = gpd.read_file(RAW / "nigeria_adm2.geojson")[["shapeName", "geometry"]].rename(
        columns={"shapeName": "lga"}
    )
    states = gpd.read_file(RAW / "nigeria_adm1.geojson")[["shapeName", "geometry"]].rename(
        columns={"shapeName": "state"}
    )
    facilities = gpd.read_file(RAW / "grid3_health_facilities_v4.gpkg")

    for frame in (lgas, states, facilities):
        if frame.crs != "EPSG:4326":
            frame.to_crs("EPSG:4326", inplace=True)

    facilities = facilities[facilities.geometry.notna()].copy()
    facilities["is_functional"] = (
        facilities["functional"].astype("string").str.strip().str.casefold().eq("functional")
    )

    lgas = assign_states(lgas, states)
    lgas["population_2024"] = population_by_lga(lgas, RAW / "nga_pop_2024_cn_1km.tif")

    joined = gpd.sjoin(
        facilities[["unique_id", "geometry", "is_functional"]],
        lgas[["lga", "state", "geometry"]].rename_geometry("lga_geometry"),
        how="left",
        predicate="within",
    )
    joined = joined[joined["lga"].notna()].copy()

    all_counts = joined.groupby("index_right")["unique_id"].size()
    functional_counts = joined[joined["is_functional"]].groupby("index_right")["unique_id"].size()

    lgas["facilities_all"] = all_counts.reindex(lgas.index).fillna(0).astype(int)
    lgas["facilities_functional"] = functional_counts.reindex(lgas.index).fillna(0).astype(int)
    lgas = add_rates(lgas, "population_2024")

    state_access = lgas.groupby("state", as_index=False).agg(
        lga_count=("lga", "count"),
        population_2024=("population_2024", "sum"),
        facilities_all=("facilities_all", "sum"),
        facilities_functional=("facilities_functional", "sum"),
    )
    state_access = add_rates(state_access, "population_2024")

    eligible = lgas[lgas["population_2024"] >= MIN_POPULATION].copy()
    lga_extremes = pd.concat(
        [
            eligible.nsmallest(10, "facilities_per_10k_all").assign(rank_group="bottom_10_facilities_per_10k"),
            eligible.nlargest(10, "facilities_per_10k_all").assign(rank_group="top_10_facilities_per_10k"),
            eligible.nlargest(10, "population_per_facility_all").assign(rank_group="top_10_population_per_facility"),
        ]
    )

    facility_summary = (
        facilities.assign(state_from_point="")
        .groupby(["facility_level", "functional"], dropna=False)
        .size()
        .reset_index(name="facility_count")
        .sort_values("facility_count", ascending=False)
    )

    lgas.drop(columns="geometry").to_csv(PROCESSED / "lga_access.csv", index=False)
    lgas.to_file(PROCESSED / "lga_access.geojson", driver="GeoJSON")
    state_access.to_csv(PROCESSED / "state_access.csv", index=False)
    lga_extremes.drop(columns="geometry").to_csv(PROCESSED / "lga_extremes.csv", index=False)
    facility_summary.to_csv(PROCESSED / "facility_summary.csv", index=False)

    print(f"Facilities with coordinates: {len(facilities):,}")
    print(f"Facilities inside an LGA: {len(joined):,}")
    print(f"Facilities outside LGAs: {len(facilities) - joined['unique_id'].nunique():,}")
    print(f"Functional facilities inside LGAs: {int(lgas['facilities_functional'].sum()):,}")
    print(f"Modelled 2024 population: {lgas['population_2024'].sum():,.0f}")
    print(f"LGAs with zero mapped facilities: {int((lgas['facilities_all'] == 0).sum())}")
    print(f"LGAs included in rankings: {len(eligible)}")


if __name__ == "__main__":
    main()

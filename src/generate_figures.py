from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"

plt.rcParams.update(
    {
        "font.family": "Segoe UI",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "figure.facecolor": "#ffffff",
        "axes.facecolor": "#ffffff",
    }
)


def save_figure(fig: plt.Figure, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, dpi=160, bbox_inches="tight")
    plt.close(fig)


def choropleth(frame: gpd.GeoDataFrame, column: str, title: str, name: str) -> None:
    values = frame[column].dropna()
    vmax = float(np.percentile(values, 95))
    fig, ax = plt.subplots(figsize=(10, 8))
    frame.plot(
        column=column,
        cmap="RdYlGn",
        vmin=0,
        vmax=vmax,
        linewidth=0.18,
        edgecolor="#ffffff",
        legend=True,
        legend_kwds={
            "label": "Mapped facilities per 10,000 people",
            "shrink": 0.68,
            "pad": 0.02,
        },
        ax=ax,
    )
    ax.set_title(title, fontsize=15, pad=14)
    ax.axis("off")
    fig.text(0.01, 0.02, "Source: GRID3, geoBoundaries, WorldPop 2024.", fontsize=8, color="#666666")
    save_figure(fig, name)


def ranked_bar(frame: pd.DataFrame, column: str, title: str, name: str, color: str) -> None:
    plot_frame = frame.copy()
    plot_frame["label"] = plot_frame["lga"] + " (" + plot_frame["state"] + ")"
    plot_frame = plot_frame.sort_values(column)
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(plot_frame["label"], plot_frame[column], color=color)
    ax.set_title(title, fontsize=14, pad=12)
    ax.set_xlabel("Mapped facilities per 10,000 people")
    ax.tick_params(axis="y", labelsize=9)
    ax.grid(axis="x", alpha=0.25)
    fig.text(0.01, 0.02, "LGAs with at least 50,000 residents.", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save_figure(fig, name)


def state_population_bar(frame: pd.DataFrame) -> None:
    plot_frame = frame.nlargest(10, "population_per_facility_all").sort_values(
        "population_per_facility_all"
    )
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.barh(plot_frame["state"], plot_frame["population_per_facility_all"], color="#d97706")
    ax.set_title("Highest population per mapped facility by state", fontsize=14, pad=12)
    ax.set_xlabel("People per mapped facility")
    ax.tick_params(axis="y", labelsize=9)
    ax.grid(axis="x", alpha=0.25)
    fig.text(0.01, 0.02, "Source: GRID3, geoBoundaries, WorldPop 2024.", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save_figure(fig, "state_population_per_facility.png")


def main() -> None:
    lga_gdf = gpd.read_file(PROCESSED / "lga_access.geojson")
    state_access = pd.read_csv(PROCESSED / "state_access.csv")
    extremes = pd.read_csv(PROCESSED / "lga_extremes.csv")

    state_geometry = lga_gdf[["state", "geometry"]].dissolve(by="state", as_index=False)
    state_gdf = state_geometry.merge(state_access, on="state", how="left")

    choropleth(
        state_gdf,
        "facilities_per_10k_all",
        "Mapped health facilities per 10,000 people by state",
        "state_facilities_per_10k.png",
    )
    choropleth(
        lga_gdf,
        "facilities_per_10k_all",
        "Mapped health facilities per 10,000 people by LGA",
        "lga_facilities_per_10k.png",
    )
    ranked_bar(
        extremes[extremes["rank_group"] == "bottom_10_facilities_per_10k"],
        "facilities_per_10k_all",
        "Lowest facility density: bottom 10 LGAs",
        "lga_bottom10.png",
        "#b91c1c",
    )
    ranked_bar(
        extremes[extremes["rank_group"] == "top_10_facilities_per_10k"],
        "facilities_per_10k_all",
        "Highest facility density: top 10 LGAs",
        "lga_top10.png",
        "#047857",
    )
    state_population_bar(state_access)
    print("Wrote five figures to reports/figures")


if __name__ == "__main__":
    main()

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


def lga_access_scatter(
    frame: pd.DataFrame, extremes: pd.DataFrame, national_rate: float
) -> None:
    plot_frame = frame[frame["population_2024"] >= 50_000].copy()
    bottom_keys = set(
        zip(
            extremes.loc[extremes["rank_group"] == "bottom_10_facilities_per_10k", "lga"],
            extremes.loc[extremes["rank_group"] == "bottom_10_facilities_per_10k", "state"],
        )
    )
    top_keys = set(
        zip(
            extremes.loc[extremes["rank_group"] == "top_10_facilities_per_10k", "lga"],
            extremes.loc[extremes["rank_group"] == "top_10_facilities_per_10k", "state"],
        )
    )
    plot_frame["group"] = "Other LGAs"
    for index, row in plot_frame.iterrows():
        key = (row["lga"], row["state"])
        if key in bottom_keys:
            plot_frame.at[index, "group"] = "Lowest 10"
        elif key in top_keys:
            plot_frame.at[index, "group"] = "Highest 10"

    colors = {
        "Other LGAs": "#94a3b8",
        "Lowest 10": "#b91c1c",
        "Highest 10": "#047857",
    }
    order = ["Other LGAs", "Lowest 10", "Highest 10"]

    fig, ax = plt.subplots(figsize=(10, 7))
    for label in order:
        subset = plot_frame[plot_frame["group"] == label]
        ax.scatter(
            subset["population_2024"],
            subset["facilities_per_10k_all"],
            s=34,
            alpha=0.72,
            color=colors[label],
            edgecolor="#ffffff",
            linewidth=0.25,
            label=label,
        )
    ax.axhline(
        national_rate,
        color="#0f766e",
        linestyle="--",
        linewidth=1.2,
        label=f"National {national_rate:.2f}",
    )
    ax.set_xscale("log")
    ax.set_title("LGA population vs mapped facility density", fontsize=14, pad=12)
    ax.set_xlabel("Modelled 2024 population, log scale")
    ax.set_ylabel("Mapped facilities per 10,000 people")
    ax.grid(alpha=0.2, which="major")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    fig.text(
        0.01,
        0.02,
        "LGAs with at least 50,000 residents. Sources: GRID3, geoBoundaries, WorldPop 2024.",
        fontsize=8,
        color="#666666",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save_figure(fig, "lga_access_scatter.png")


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
    population = float(lga_gdf["population_2024"].sum())
    mapped = float(lga_gdf["facilities_all"].sum())
    lga_access_scatter(lga_gdf, extremes, mapped / population * 10_000)
    print("Wrote six figures to reports/figures")


if __name__ == "__main__":
    main()

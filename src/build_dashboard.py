from __future__ import annotations

from html import escape
from pathlib import Path
from shutil import copy2
from string import Template

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
DASHBOARD = ROOT / "dashboard"
DOCS = ROOT / "docs"

CHARTS = [
    "state_facilities_per_10k.png",
    "lga_facilities_per_10k.png",
    "lga_bottom10.png",
    "lga_top10.png",
    "state_population_per_facility.png",
]

STYLES = """* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: Segoe UI, Arial, sans-serif;
  color: #dbe7f3;
  background: #081b20;
}
.dashboard { max-width: 1260px; margin: 0 auto; padding: 28px 24px 40px; }
.hero {
  background: linear-gradient(135deg, #0d3b3f, #0b2630);
  border: 1px solid #1d4d50;
  border-radius: 16px;
  padding: 28px 32px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;
}
.eyebrow { font-size: 11px; letter-spacing: .16em; text-transform: uppercase; color: #9fb8ba; font-weight: 700; }
.hero h1 { margin: 8px 0 7px; font-size: clamp(24px, 3vw, 34px); line-height: 1.15; color: #f4f8fc; }
.hero p { margin: 0; color: #9fb8ba; font-size: 14px; }
.period { text-align: right; min-width: 190px; }
.period span { display: block; font-size: 10px; letter-spacing: .12em; text-transform: uppercase; color: #9fb8ba; }
.period strong { display: block; margin-top: 6px; font-size: 20px; color: #f4f8fc; }
.kpis { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; margin: 20px 0; }
.kpi, .panel {
  background: #102c31;
  border: 1px solid #214f52;
  border-radius: 14px;
  padding: 18px 20px;
  box-shadow: 0 12px 28px rgba(0, 0, 0, .22);
}
.panel { padding: 22px; }
.kpi .label { font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: #9fb8ba; font-weight: 800; }
.kpi .value { margin-top: 8px; font-size: 30px; font-weight: 800; color: #f4f8fc; line-height: 1; }
.kpi .meta { display: block; margin-top: 8px; color: #9fb8ba; font-size: 12px; }
.summary { margin-bottom: 18px; border-left: 4px solid #34b3a3; }
.summary p { margin: 10px 0 0; font-size: 14px; line-height: 1.65; color: #c6d8d8; }
.panel h2 { margin: 0; font-size: 18px; color: #f4f8fc; }
.kicker { margin: 5px 0 16px; color: #9fb8ba; font-size: 12px; }
.main-grid, .chart-grid { display: grid; gap: 18px; }
.main-grid { grid-template-columns: minmax(0, 1.55fr) minmax(360px, 1fr); align-items: stretch; }
.chart-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); margin-top: 18px; }
.chart img {
  display: block;
  width: 100%;
  max-height: 390px;
  object-fit: contain;
  background: #fff;
  border: 1px solid #2b4a4d;
  border-radius: 10px;
}
.primary .chart img { max-height: 430px; }
table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
th { text-align: left; font-size: 10px; letter-spacing: .08em; text-transform: uppercase; color: #9fb8ba; padding: 0 8px 8px 0; border-bottom: 1px solid #2b4a4d; }
td { padding: 9px 8px 9px 0; border-bottom: 1px solid #214f52; vertical-align: top; }
.num { text-align: right; white-space: nowrap; }
.low { color: #f0a06a; font-weight: 800; }
.high { color: #7fd1b0; font-weight: 800; }
table.wide { font-size: 11.5px; }
table.wide th, table.wide td { padding: 6px 7px; }
.callout { margin-top: 14px; padding: 12px 14px; border-radius: 10px; background: #0d2529; color: #9fb8ba; font-size: 12px; line-height: 1.55; }
footer { margin-top: 20px; padding: 16px 20px; display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; color: #9fb8ba; font-size: 11px; }
@media (max-width: 980px) {
  .kpis { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .main-grid, .chart-grid { grid-template-columns: 1fr; }
}
@media (max-width: 620px) {
  .dashboard { padding: 16px 12px 28px; }
  .hero { align-items: flex-start; flex-direction: column; padding: 22px; }
  .period { text-align: left; }
  .kpis { grid-template-columns: 1fr; }
  .panel { padding: 18px; }
}
"""


def population_text(value: float) -> str:
    return f"{value / 1_000_000:.1f}m"


def main() -> None:
    DASHBOARD.mkdir(exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    (DASHBOARD / "dashboard.css").write_text(STYLES, encoding="utf-8")
    (DOCS / "dashboard.css").write_text(STYLES, encoding="utf-8")

    lga = pd.read_csv(PROCESSED / "lga_access.csv")
    state = pd.read_csv(PROCESSED / "state_access.csv")
    extremes = pd.read_csv(PROCESSED / "lga_extremes.csv")

    population = lga["population_2024"].sum()
    mapped = int(lga["facilities_all"].sum())
    functional = int(lga["facilities_functional"].sum())
    national_rate = mapped / population * 10_000

    bottom_state = state.sort_values("facilities_per_10k_all").iloc[0]
    top_state = state.sort_values("facilities_per_10k_all").iloc[-1]
    bottom_lga = extremes[extremes["rank_group"] == "bottom_10_facilities_per_10k"].iloc[0]
    top_lga = extremes[extremes["rank_group"] == "top_10_facilities_per_10k"].iloc[-1]
    ranked = int((lga["population_2024"] >= 50_000).sum())

    state_rows = []
    low_states = state.nsmallest(5, "facilities_per_10k_all")
    high_states = state.nlargest(5, "facilities_per_10k_all")
    for label, frame, css in [
        ("Lowest", low_states, "low"),
        ("Highest", high_states, "high"),
    ]:
        for _, row in frame.iterrows():
            state_rows.append(
                "<tr><td>{label}</td><td>{state}</td><td class='num'>{value:.2f}</td></tr>".format(
                    label=label,
                    state=escape(str(row["state"])),
                    value=float(row["facilities_per_10k_all"]),
                    css=css,
                )
            )

    lga_rows = []
    for _, row in extremes.iterrows():
        group = str(row["rank_group"])
        css = "low" if group.startswith("bottom") or group.endswith("population_per_facility") else "high"
        lga_rows.append(
            "<tr><td>{group}</td><td>{lga}</td><td>{state}</td><td class='num'>{value:.2f}</td></tr>".format(
                group=escape(group.replace("_", " ")),
                lga=escape(str(row["lga"])),
                state=escape(str(row["state"])),
                value=float(row["facilities_per_10k_all"]),
                css=css,
            )
        )

    narrative = (
        f"Among {ranked} LGAs with at least 50,000 residents, mapped facility density ranges from "
        f"{float(bottom_lga['facilities_per_10k_all']):.2f} per 10,000 in {bottom_lga['lga']} to "
        f"{float(top_lga['facilities_per_10k_all']):.2f} in {top_lga['lga']}. "
        f"At state level, {bottom_state['state']} is lowest at {float(bottom_state['facilities_per_10k_all']):.2f}, "
        f"while {top_state['state']} is highest at {float(top_state['facilities_per_10k_all']):.2f}. "
        f"These are mapped facilities, not verified service capacity."
    )

    for chart in CHARTS:
        copy2(FIGURES / chart, DASHBOARD / chart)
        copy2(FIGURES / chart, DOCS / chart)

    html = Template(
        """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapping Health Facility Access</title>
<link rel="stylesheet" href="dashboard.css">
</head>
<body>
<div class="dashboard">
  <header class="hero">
    <div>
      <div class="eyebrow">Health facility access monitor</div>
      <h1>Mapping Health Facility Access</h1>
      <p>Where mapped health facility supply is thin relative to population</p>
    </div>
    <div class="period">
      <span>Facilities</span>
      <strong>GRID3 v4.0</strong>
      <span style="margin-top:8px">Population: WorldPop 2024</span>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi">
      <div class="label">Mapped facilities</div>
      <div class="value">$mapped_k</div>
      <span class="meta">With usable coordinates</span>
      <span class="meta">$functional_k recorded functional</span>
    </div>
    <div class="kpi">
      <div class="label">National density</div>
      <div class="value">$national_rate</div>
      <span class="meta">Mapped facilities per 10,000</span>
    </div>
    <div class="kpi">
      <div class="label">Modelled population</div>
      <div class="value">$population_m</div>
      <span class="meta">WorldPop 2024, 1 km</span>
    </div>
    <div class="kpi">
      <div class="label">LGAs ranked</div>
      <div class="value">$ranked</div>
      <span class="meta">At least 50,000 residents</span>
    </div>
  </section>

  <section class="panel summary">
    <h2>Access read</h2>
    <p>$narrative</p>
    <div class="callout">Interpretation is descriptive. GRID3 is non-exhaustive and the functional field is incomplete, so these values measure mapped facility density, not confirmed service availability.</div>
  </section>

  <div class="main-grid">
    <section class="panel primary">
      <h2>State-level facility density</h2>
      <p class="kicker">Mapped facilities per 10,000 people</p>
      <div class="chart"><img src="state_facilities_per_10k.png" alt="State facility density map"></div>
    </section>

    <section class="panel">
      <h2>State extremes</h2>
      <p class="kicker">Lowest and highest state values</p>
      <table>
        <thead><tr><th>Group</th><th>State</th><th class="num">Per 10k</th></tr></thead>
        <tbody>$state_rows</tbody>
      </table>
    </section>
  </div>

  <div class="chart-grid">
    <section class="panel">
      <h2>LGA-level facility density</h2>
      <p class="kicker">Mapped facilities per 10,000 people</p>
      <div class="chart"><img src="lga_facilities_per_10k.png" alt="LGA facility density map"></div>
    </section>

    <section class="panel">
      <h2>Lowest-density LGAs</h2>
      <p class="kicker">Bottom 10 by mapped facilities per 10,000</p>
      <div class="chart"><img src="lga_bottom10.png" alt="Bottom ten LGAs"></div>
    </section>

    <section class="panel">
      <h2>Highest-density LGAs</h2>
      <p class="kicker">Top 10 by mapped facilities per 10,000</p>
      <div class="chart"><img src="lga_top10.png" alt="Top ten LGAs"></div>
    </section>

    <section class="panel">
      <h2>Population per facility</h2>
      <p class="kicker">States with the highest people per mapped facility</p>
      <div class="chart"><img src="state_population_per_facility.png" alt="Population per facility by state"></div>
    </section>
  </div>

  <section class="panel" style="margin-top:18px">
    <h2>Top and bottom 10 LGAs</h2>
    <p class="kicker">Ranked among LGAs with at least 50,000 residents</p>
    <table class="wide">
      <thead><tr><th>Group</th><th>LGA</th><th>State</th><th class="num">Per 10k</th></tr></thead>
      <tbody>$lga_rows</tbody>
    </table>
  </section>

  <footer>
    <span>Sources: GRID3 NGA Health Facilities v4.0; geoBoundaries Nigeria ADM1/ADM2; WorldPop 2024.</span>
    <span>Mapped supply relative to modelled population, not verified access.</span>
  </footer>
</div>
</body>
</html>
"""
    ).substitute(
        mapped_k=f"{mapped / 1000:.1f}k",
        functional_k=f"{functional / 1000:.1f}k",
        national_rate=f"{national_rate:.2f}",
        population_m=population_text(population),
        ranked=str(ranked),
        narrative=escape(narrative),
        state_rows="".join(state_rows),
        lga_rows="".join(lga_rows),
    )

    (DASHBOARD / "index.html").write_text(html, encoding="utf-8")
    (DOCS / "dashboard.html").write_text(html, encoding="utf-8")
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print("Wrote dashboard/index.html, docs/dashboard.html and docs/index.html")


if __name__ == "__main__":
    main()

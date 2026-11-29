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
    "lga_access_scatter.png",
]

STYLES = """* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: Segoe UI, Arial, sans-serif;
  color: #17352e;
  background: #f3f6f1;
}
a { color: inherit; text-decoration: none; }
.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  background: rgba(255, 255, 255, .94);
  border-bottom: 1px solid #d8e4dc;
  backdrop-filter: blur(10px);
}
.topbar-inner {
  max-width: 1280px;
  margin: 0 auto;
  padding: 12px 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}
.brand { display: flex; align-items: center; gap: 11px; }
.mark {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: 11px;
  background: #0f766e;
  color: #ffffff;
  font-weight: 800;
  font-size: 13px;
  letter-spacing: .04em;
}
.brand strong { display: block; font-size: 14px; }
.brand small { display: block; color: #6b7f77; font-size: 11px; margin-top: 2px; }
nav { display: flex; gap: 22px; color: #47645b; font-size: 12px; font-weight: 700; }
nav a:hover { color: #0f766e; }
.shell { max-width: 1280px; margin: 0 auto; padding: 24px 24px 44px; }
.hero {
  background: linear-gradient(125deg, #116b54, #0a3f35 68%, #07302a);
  color: #ffffff;
  border-radius: 22px;
  padding: 32px 36px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
  box-shadow: 0 18px 40px rgba(7, 48, 42, .18);
}
.tag {
  display: inline-block;
  padding: 6px 11px;
  border: 1px solid rgba(255, 255, 255, .35);
  border-radius: 999px;
  font-size: 10px;
  letter-spacing: .14em;
  text-transform: uppercase;
  font-weight: 800;
  color: #d8f3e6;
}
.hero h1 { margin: 14px 0 8px; font-size: clamp(27px, 3.4vw, 42px); line-height: 1.1; }
.hero p { margin: 0; color: #d8f3e6; font-size: 15px; }
.hero-meter {
  min-width: 210px;
  padding: 18px 20px;
  border-radius: 16px;
  border: 1px solid rgba(255, 255, 255, .24);
  background: rgba(255, 255, 255, .1);
  text-align: right;
}
.hero-meter span { display: block; color: #d8f3e6; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; font-weight: 800; }
.hero-meter strong { display: block; font-size: 38px; line-height: 1; margin: 8px 0 5px; }
.hero-meter small { color: #c6e6d8; font-size: 11px; }
.stat-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
  margin: 18px 0;
}
.stat {
  background: #ffffff;
  border: 1px solid #d8e4dc;
  border-top: 3px solid #0f766e;
  border-radius: 14px;
  padding: 16px 18px;
  box-shadow: 0 8px 22px rgba(15, 61, 47, .05);
}
.stat span { display: block; color: #6b7f77; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; font-weight: 800; }
.stat strong { display: block; margin: 7px 0 4px; font-size: 28px; line-height: 1; color: #123d33; }
.stat small { color: #6b7f77; font-size: 11px; }
.card {
  background: #ffffff;
  border: 1px solid #d8e4dc;
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 10px 28px rgba(15, 61, 47, .06);
}
.card h2 { margin: 0; font-size: 17px; color: #123d33; }
.card p { color: #6b7f77; font-size: 12px; line-height: 1.6; }
.card-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  margin-bottom: 14px;
}
.card-head p { margin: 5px 0 0; }
.pill {
  flex-shrink: 0;
  padding: 5px 10px;
  border-radius: 999px;
  background: #e6f4ee;
  color: #0f766e;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: .08em;
  text-transform: uppercase;
}
.map-layout { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(320px, 1fr); gap: 18px; align-items: stretch; }
.map-card { display: flex; flex-direction: column; }
.map-frame, .chart-frame {
  background: #eef3ee;
  border-radius: 12px;
  padding: 8px;
}
.map-frame { flex: 1; display: grid; place-items: center; }
.map-frame img, .chart-frame img {
  display: block;
  width: 100%;
  max-height: 520px;
  object-fit: contain;
  background: #ffffff;
  border-radius: 8px;
}
.source-line { margin: 12px 2px 0; font-size: 11px !important; }
.side-stack { display: grid; grid-template-rows: auto 1fr; gap: 18px; }
.read-card { border-left: 5px solid #0f766e; }
.read-card p { color: #38534b; font-size: 13px; margin: 12px 0; }
.flag {
  padding: 12px 14px;
  border-radius: 10px;
  background: #fff7ed;
  border: 1px solid #fed7aa;
  color: #7c2d12;
  font-size: 11px;
  line-height: 1.55;
}
.range-card h2 { margin-bottom: 12px; }
.range-cols { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }
.range-cols h3 { margin: 0 0 9px; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; color: #6b7f77; }
.rank-list { list-style: none; padding: 0; margin: 0; counter-reset: rank; }
.rank-list li {
  counter-increment: rank;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 7px 0;
  border-bottom: 1px solid #e5ece7;
  font-size: 12px;
}
.rank-list li::before {
  content: counter(rank, decimal-leading-zero);
  color: #9baca4;
  font-size: 10px;
  font-weight: 800;
  margin-right: 6px;
}
.rank-list span { flex: 1; }
.rank-list strong { color: #b91c1c; }
.high-list strong { color: #047857; }
.duo { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 18px; margin-top: 18px; }
.chart-frame img { max-height: 400px; }
.table-card { margin-top: 18px; }
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 12px; }
th { text-align: left; color: #6b7f77; font-size: 10px; letter-spacing: .08em; text-transform: uppercase; padding: 0 10px 8px 0; border-bottom: 1px solid #d8e4dc; }
td { padding: 8px 10px 8px 0; border-bottom: 1px solid #e5ece7; vertical-align: top; }
.num { text-align: right; white-space: nowrap; }
.low { color: #b91c1c; font-weight: 800; }
.high { color: #047857; font-weight: 800; }
.support-grid { display: grid; grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr); gap: 18px; margin-top: 18px; }
.support-card { display: flex; flex-direction: column; }
.support-card .chart-frame { margin-top: 12px; }
.chart-frame.compact img { max-height: 300px; }
.method-list { margin: 14px 0 0; padding-left: 18px; color: #47645b; font-size: 12px; line-height: 1.75; }
footer {
  margin-top: 22px;
  padding: 16px 4px 0;
  display: flex;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  color: #6b7f77;
  font-size: 11px;
  border-top: 1px solid #d8e4dc;
}
@media (max-width: 1080px) {
  .map-layout, .support-grid { grid-template-columns: 1fr; }
  .stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 800px) {
  .duo { grid-template-columns: 1fr; }
  nav { display: none; }
}
@media (max-width: 620px) {
  .topbar-inner, .shell { padding-left: 14px; padding-right: 14px; }
  .hero { align-items: flex-start; flex-direction: column; padding: 24px; }
  .hero-meter { text-align: left; width: 100%; }
  .stat-grid { grid-template-columns: 1fr; }
  .range-cols { grid-template-columns: 1fr; }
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

    population = float(lga["population_2024"].sum())
    mapped = int(lga["facilities_all"].sum())
    functional = int(lga["facilities_functional"].sum())
    national_rate = mapped / population * 10_000
    functional_pct = functional / mapped * 100

    bottom_state = state.sort_values("facilities_per_10k_all").iloc[0]
    top_state = state.sort_values("facilities_per_10k_all").iloc[-1]
    bottom_lga = extremes[extremes["rank_group"] == "bottom_10_facilities_per_10k"].iloc[0]
    top_lga = extremes[extremes["rank_group"] == "top_10_facilities_per_10k"].iloc[-1]
    ranked = int((lga["population_2024"] >= 50_000).sum())

    low_state_items = "".join(
        "<li><span>{state}</span><strong>{value:.2f}</strong></li>".format(
            state=escape(str(row["state"])),
            value=float(row["facilities_per_10k_all"]),
        )
        for _, row in state.nsmallest(5, "facilities_per_10k_all").iterrows()
    )
    high_state_items = "".join(
        "<li><span>{state}</span><strong>{value:.2f}</strong></li>".format(
            state=escape(str(row["state"])),
            value=float(row["facilities_per_10k_all"]),
        )
        for _, row in state.nlargest(5, "facilities_per_10k_all").iterrows()
    )

    lga_rows = "".join(
        "<tr><td>{group}</td><td>{lga}</td><td>{state}</td><td class='num'>{value:.2f}</td></tr>".format(
            group=escape(str(row["rank_group"]).replace("_", " ")),
            lga=escape(str(row["lga"])),
            state=escape(str(row["state"])),
            value=float(row["facilities_per_10k_all"]),
        )
        for _, row in extremes.iterrows()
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
<title>Health Access Atlas | Nigeria</title>
<link rel="stylesheet" href="dashboard.css">
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <span class="mark">HA</span>
      <div><strong>Health Access Atlas</strong><small>Nigeria · GRID3 v4 · WorldPop 2024</small></div>
    </div>
    <nav>
      <a href="#map">Map</a>
      <a href="#gaps">Gaps</a>
      <a href="#tables">Rankings</a>
      <a href="#method">Method</a>
    </nav>
  </div>
</header>

<div class="shell">
  <section class="hero">
    <div>
      <div class="tag">Spatial access monitor</div>
      <h1>Mapping Health Facility Access</h1>
      <p>Where mapped health facility supply is thin relative to population.</p>
    </div>
    <div class="hero-meter">
      <span>National benchmark</span>
      <strong>$national_rate</strong>
      <small>facilities per 10,000 people</small>
    </div>
  </section>

  <section class="stat-grid">
    <article class="stat">
      <span>Mapped facilities</span>
      <strong>$mapped_k</strong>
      <small>$functional_k recorded functional ($functional_pct%)</small>
    </article>
    <article class="stat">
      <span>National density</span>
      <strong>$national_rate</strong>
      <small>facilities per 10,000 residents</small>
    </article>
    <article class="stat">
      <span>Modelled population</span>
      <strong>$population_m</strong>
      <small>WorldPop 2024, 1 km</small>
    </article>
    <article class="stat">
      <span>LGAs ranked</span>
      <strong>$ranked</strong>
      <small>at least 50,000 residents</small>
    </article>
  </section>

  <main class="map-layout" id="map">
    <section class="card map-card">
      <div class="card-head">
        <div><h2>LGA facility density</h2><p>Mapped facilities per 10,000 residents</p></div>
        <span class="pill">Choropleth</span>
      </div>
      <div class="map-frame"><img src="lga_facilities_per_10k.png" alt="LGA facility density map"></div>
      <p class="source-line">Darker green means more mapped facilities per 10,000 residents. Pale areas mean fewer.</p>
    </section>

    <aside class="side-stack">
      <section class="card read-card">
        <h2>What stands out</h2>
        <p>$narrative</p>
        <div class="flag">Mapped supply, not verified access. GRID3 is non-exhaustive and the functional field is incomplete.</div>
      </section>
      <section class="card range-card">
        <h2>State range</h2>
        <div class="range-cols">
          <div><h3>Lowest</h3><ol class="rank-list">$low_state_items</ol></div>
          <div><h3>Highest</h3><ol class="rank-list high-list">$high_state_items</ol></div>
        </div>
      </section>
    </aside>
  </main>

  <section class="duo" id="gaps">
    <article class="card chart-card">
      <div class="card-head">
        <div><h2>State view</h2><p>The broader pattern behind the LGA map</p></div>
        <span class="pill">State</span>
      </div>
      <div class="chart-frame"><img src="state_facilities_per_10k.png" alt="State facility density map"></div>
    </article>
    <article class="card chart-card">
      <div class="card-head">
        <div><h2>Population vs density</h2><p>Where large populations meet thin mapped supply</p></div>
        <span class="pill">Scatter</span>
      </div>
      <div class="chart-frame"><img src="lga_access_scatter.png" alt="LGA population versus facility density"></div>
    </article>
  </section>

  <section class="duo" id="tables">
    <article class="card chart-card">
      <div class="card-head">
        <div><h2>Lowest-density LGAs</h2><p>Bottom 10 by mapped facilities per 10,000</p></div>
        <span class="pill">Gap</span>
      </div>
      <div class="chart-frame"><img src="lga_bottom10.png" alt="Lowest-density LGAs"></div>
    </article>
    <article class="card chart-card">
      <div class="card-head">
        <div><h2>Highest-density LGAs</h2><p>Top 10 by mapped facilities per 10,000</p></div>
        <span class="pill">Peak</span>
      </div>
      <div class="chart-frame"><img src="lga_top10.png" alt="Highest-density LGAs"></div>
    </article>
  </section>

  <section class="card table-card">
    <div class="card-head">
      <div><h2>Top and bottom 10 LGAs</h2><p>Ranked among LGAs with at least 50,000 residents</p></div>
      <span class="pill">Rankings</span>
    </div>
    <div class="table-wrap">
      <table class="wide">
        <thead><tr><th>Group</th><th>LGA</th><th>State</th><th class="num">Per 10k</th></tr></thead>
        <tbody>$lga_rows</tbody>
      </table>
    </div>
  </section>

  <section class="support-grid" id="method">
    <article class="card support-card">
      <div class="card-head">
        <div><h2>Population per facility</h2><p>The same gap viewed as people sharing each mapped facility</p></div>
        <span class="pill">Pressure</span>
      </div>
      <div class="chart-frame compact"><img src="state_population_per_facility.png" alt="Population per mapped facility by state"></div>
    </article>
    <article class="card support-card">
      <div class="card-head">
        <div><h2>Method and limits</h2><p>What this view can and cannot say</p></div>
        <span class="pill">Care</span>
      </div>
      <ul class="method-list">
        <li>Facility points are spatially joined to LGA and state boundaries.</li>
        <li>WorldPop 2024 raster cells are summed by LGA, then aggregated to state.</li>
        <li>Only LGAs with at least 50,000 residents are ranked.</li>
        <li>Registered is not the same as functional; the functional field is incomplete.</li>
        <li>These are mapped supply ratios, not travel time, service quality or actual use.</li>
      </ul>
    </article>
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
        national_rate=f"{national_rate:.2f}",
        mapped_k=f"{mapped / 1000:.1f}k",
        functional_k=f"{functional / 1000:.1f}k",
        functional_pct=f"{functional_pct:.0f}",
        population_m=population_text(population),
        ranked=str(ranked),
        narrative=escape(narrative),
        low_state_items=low_state_items,
        high_state_items=high_state_items,
        lga_rows=lga_rows,
    )

    (DASHBOARD / "index.html").write_text(html, encoding="utf-8")
    (DOCS / "dashboard.html").write_text(html, encoding="utf-8")
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    print("Wrote map-first dashboard to dashboard/index.html, docs/dashboard.html and docs/index.html")


if __name__ == "__main__":
    main()

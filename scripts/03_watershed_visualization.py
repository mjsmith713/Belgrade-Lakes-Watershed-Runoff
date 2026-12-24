import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from pathlib import Path

base_dir = Path(r"S:/Belgrade_Lakes_Watershed_Runoff")
ws_gdf = gpd.read_file(base_dir / "processed_data" / "belgrade_watersheds_utm19n.gpkg", layer="watersheds")
rank_df = pd.read_csv(base_dir / "outputs" / "belgrade_watershed_runoff_ranking.csv")

ws_gdf["ws_id"] = range(1, len(ws_gdf) + 1)
rank_df["ws_id"] = rank_df.index + 1
merged = ws_gdf.merge(rank_df, on="ws_id", how="left").fillna({"High_Risk_km2": 0})

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5), dpi=300)

merged.plot(
    column="High_Risk_km2", cmap="YlOrRd", linewidth=0.4, edgecolor="#444444",
    legend=True, legend_kwds={"label": "High-Risk Runoff Area (>8% Slope Dev/Ag, km²)", "shrink": 0.75},
    ax=ax1
)
ax1.set_title("Readfield & Belgrade Lakes Sub-Watershed Runoff Risk", fontweight="bold", fontsize=11)
ax1.set_xlabel("UTM Zone 19N Easting (m)")
ax1.set_ylabel("UTM Zone 19N Northing (m)")

top12 = rank_df.head(12).iloc[::-1]
labels = [f"{n[:22]} ({s:.1f}% slope)" for n, s in zip(top12["Watershed_Name"], top12["Mean_Slope_Pct"])]
ax2.barh(labels, top12["High_Risk_km2"], color="#d95f0e", edgecolor="#662506")
ax2.set_title("Top 12 Sub-Watersheds by Steep Dev/Ag Runoff Area", fontweight="bold", fontsize=11)
ax2.set_xlabel("High-Risk Area (>8% Slope, km²)")
ax2.grid(axis="x", linestyle="--", alpha=0.4)

plt.tight_layout()
out_png = base_dir / "outputs" / "belgrade_runoff_risk_summary.png"
plt.savefig(out_png)
print(f"Saved 300-DPI Watershed Runoff Map & Chart -> {out_png}")

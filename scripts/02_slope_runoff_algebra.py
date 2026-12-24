import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.warp import reproject, Resampling
from rasterio.features import rasterize
from pathlib import Path

base_dir = Path(r"S:/Belgrade_Lakes_Watershed_Runoff")
proc_dir = base_dir / "processed_data"
out_dir = base_dir / "outputs"

ws_gdf = gpd.read_file(proc_dir / "belgrade_watersheds_utm19n.gpkg", layer="watersheds")
ws_gdf["ws_id"] = np.arange(1, len(ws_gdf) + 1)
print(f"Loaded {len(ws_gdf)} watersheds | Bounds: {ws_gdf.total_bounds.round(0)}")

minx, miny, maxx, maxy = ws_gdf.total_bounds
res = 10.0
width = int(np.ceil((maxx - minx) / res))
height = int(np.ceil((maxy - miny) / res))
dst_transform = rasterio.transform.from_origin(minx, maxy, res, res)

dem_utm = np.full((height, width), np.nan, dtype=np.float32)
with rasterio.open(proc_dir / "belgrade_dem_10m_clip.tif") as src:
    reproject(
        source=rasterio.band(src, 1),
        destination=dem_utm,
        src_transform=src.transform,
        src_crs=src.crs,
        dst_transform=dst_transform,
        dst_crs="EPSG:26919",
        resampling=Resampling.bilinear,
        dst_nodata=np.nan,
    )

nlcd_utm = np.zeros((height, width), dtype=np.uint8)
with rasterio.open(proc_dir / "belgrade_nlcd_2025_clip.tif") as src:
    reproject(
        source=rasterio.band(src, 1),
        destination=nlcd_utm,
        src_transform=src.transform,
        src_crs=src.crs,
        dst_transform=dst_transform,
        dst_crs="EPSG:26919",
        resampling=Resampling.nearest,
        dst_nodata=0,
    )
print(f"Aligned DEM & NLCD grids: {width}x{height} px at {res}m resolution")

dz_dy, dz_dx = np.gradient(dem_utm, res, res)
slope_pct = np.hypot(dz_dx, dz_dy) * 100.0

dev_ag_mask = np.isin(nlcd_utm, [21, 22, 23, 24, 81, 82])
steep_mask = slope_pct > 8.0

risk_grid = np.zeros((height, width), dtype=np.uint8)
risk_grid[dev_ag_mask & (~steep_mask)] = 1
risk_grid[dev_ag_mask & steep_mask] = 2

out_risk_tif = out_dir / "belgrade_runoff_risk_10m.tif"
with rasterio.open(
    out_risk_tif, "w", driver="GTiff", height=height, width=width, count=1,
    dtype=np.uint8, crs="EPSG:26919", transform=dst_transform, compress="lzw", nodata=0
) as dst:
    dst.write(risk_grid, 1)
print(f"Saved 10m Runoff Risk Raster -> {out_risk_tif.name} | High-Risk Pixels: {(risk_grid == 2).sum():,}")

ws_raster = rasterize(
    [(geom, wid) for geom, wid in zip(ws_gdf.geometry, ws_gdf["ws_id"])],
    out_shape=(height, width), transform=dst_transform, fill=0, dtype=np.int32
)

records = []
for _, row in ws_gdf.iterrows():
    wid = row["ws_id"]
    in_ws = ws_raster == wid
    total_px = int(in_ws.sum())
    if total_px == 0:
        continue
    high_px = int((in_ws & (risk_grid == 2)).sum())
    mod_px = int((in_ws & (risk_grid == 1)).sum())
    name = row["POND98"] or row["RIVER"] or row["BROOK"] or f"Subwatershed_{wid}"
    records.append({
        "Watershed_Name": str(name).strip(),
        "HUC": row["HUC"],
        "Area_km2": row["area_km2"],
        "Mean_Slope_Pct": round(float(np.nanmean(slope_pct[in_ws])), 2),
        "Mod_Runoff_km2": round(mod_px * 0.0001, 3),
        "High_Risk_km2": round(high_px * 0.0001, 3),
        "High_Risk_Share_Pct": round((high_px / total_px) * 100.0, 2),
    })

rank_df = pd.DataFrame(records).sort_values("High_Risk_km2", ascending=False)
rank_df.to_csv(out_dir / "belgrade_watershed_runoff_ranking.csv", index=False)
print("\n=== TOP 15 BELGRADE LAKES / READFIELD HIGH-RISK RUNOFF SUB-WATERSHEDS ===")
print(rank_df.head(15).to_string(index=False))

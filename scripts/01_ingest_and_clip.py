import geopandas as gpd
import rasterio
from rasterio.mask import mask
from pathlib import Path

base_dir = Path(r"S:/Belgrade_Lakes_Watershed_Runoff")
raw_dir = base_dir / "data_raw"
proc_dir = base_dir / "processed_data"

shp_path = next(raw_dir.rglob("*.shp"))
print(f"Loading watershed layer: {shp_path.name}")
ws_gdf = gpd.read_file(shp_path).to_crs("EPSG:26919")
ws_gdf["geometry"] = ws_gdf.geometry.make_valid()
print(f"Total statewide drainage divides: {len(ws_gdf)} | Columns: {list(ws_gdf.columns)}")

# Filter to Readfield & Belgrade Lakes watersheds using spatial bounding box around Readfield/Belgrade (EPSG:26919)
belgrade_ws = ws_gdf.cx[415000:436000, 4908000:4935000].copy()
belgrade_ws["area_km2"] = (belgrade_ws.geometry.area / 1e6).round(2)
out_gpkg = proc_dir / "belgrade_watersheds_utm19n.gpkg"
belgrade_ws.to_file(out_gpkg, layer="watersheds", driver="GPKG")
print(f"Saved {len(belgrade_ws)} Readfield/Belgrade sub-watersheds ({belgrade_ws['area_km2'].sum():.1f} km2 total) -> {out_gpkg.name}")

for label, pattern, out_name in [
    ("10m USGS 3DEP DEM", "*n45w070*.tif", "belgrade_dem_10m_clip.tif"),
    ("2025 Annual NLCD", "*NLCD*.tif", "belgrade_nlcd_2025_clip.tif"),
]:
    src_tif = next(raw_dir.glob(pattern))
    with rasterio.open(src_tif) as src:
        mask_geom = belgrade_ws.to_crs(src.crs).geometry.tolist()
        clipped_arr, clipped_transform = mask(src, mask_geom, crop=True)
        out_meta = src.meta.copy()
        out_meta.update({
            "height": clipped_arr.shape[1],
            "width": clipped_arr.shape[2],
            "transform": clipped_transform,
            "compress": "lzw",
        })
        out_tif = proc_dir / out_name
        with rasterio.open(out_tif, "w", **out_meta) as dst:
            dst.write(clipped_arr)
        print(f"Clipped {label}: {clipped_arr.shape[2]}x{clipped_arr.shape[1]} px -> {out_tif.name}")

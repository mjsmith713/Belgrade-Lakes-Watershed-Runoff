Engineering & Cartographic Log: Belgrade Lakes & Readfield Watershed Runoff Model


Entry 1 — Multi-CRS Raster Clipping & Watershed Selection (01_ingest_and_clip.py)

• Objective: Isolate the Readfield and Belgrade Lakes drainage basins from the statewide Maine Drainage Divides layer (8,500 polygons) and clip heterogeneous elevation (EPSG:4269) and land-cover (EPSG:5070) GeoTIFFs without CRS distortion.
• Methodology & Findings:
	• Projected MedrdvdPoly.shp to NAD83 / UTM Zone 19N (EPSG:26919), validated geometries via .make_valid(), and extracted 109 sub-watersheds (845.9 km² total) into belgrade_watersheds_utm19n.gpkg.
	• Reprojected the watershed mask dynamically into each source raster's native CRS inside rasterio.mask.mask() to crop belgrade_dem_10m_clip.tif (3047 x 4261 px) and belgrade_nlcd_2025_clip.tif (1017 x 1483 px).

Entry 2 — Unified 10m Metric Grid & Vectorized Slope Algebra (02_slope_runoff_algebra.py)

• Objective: Perform pixel-for-pixel map algebra between continuous elevation slope and categorical 2025 NLCD land cover.
• Methodology & Findings:
	• Resampled elevation (Resampling.bilinear) and land cover (Resampling.nearest) onto a shared 3365 x 4374 px (10.0 m) EPSG:26919 grid (14.7 million cells).
	• Computed partial elevation derivatives (np.gradient) to derive true percent slope and isolated developed/agricultural pixels (NLCD 21–24, 81–82) on slopes exceeding 8.0%, identifying 337,555 high-risk pixels (33.76 km²).
	• Rasterized 109 watershed IDs (rasterio.features.rasterize) to tabulate exact high-risk runoff area and mean slope per catchment in belgrade_watershed_runoff_ranking.csv.

Entry 3 — Cartographic Hillshade Calibration & Multi-Scale UTM Grids (QGIS 3.44)

• Objective: Present 10m runoff risk corridors clearly over 3D terrain relief alongside a statewide Maine locator map.
• Methodology & Findings:
	• Calibrated the EPSG:4269 DEM hillshade Z Factor to 0.000012 (accounting for degree-to-meter unit scaling at 44.4° N) with multidirectional illumination blended over Esri Dark Gray.
	• Applied dual-scale EPSG:26919 UTM grids (10,000 m interval on the main Belgrade Lakes frame; 100,000 m interval on the statewide Maine inset) to prevent coordinate label overlap, exporting Belgrade_Lakes_Runoff_Layout.png (3507 x 2480 px).
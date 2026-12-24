Terrain-Driven Phosphorus Runoff Risk Across Readfield & the Belgrade Lakes Watersheds

Author: Micah Smith, P.E., MSPM | Husson University GIS Certificate
Study Area: Readfield, Belgrade, Sidney, Augusta & Winthrop, Maine (109 Sub-Watersheds, 845.9 km²)
Coordinate Datum: NAD83 / UTM Zone 19N (EPSG:26919)
Software Stack: Python 3.13 (GeoPandas, Rasterio, NumPy, Pandas, Matplotlib) & QGIS 3.44 LTR

Project Overview

Eutrophication and phosphorus-driven algal blooms threaten water quality across central Maine's Belgrade Lakes chain and Cobbosseecontee watershed. This project integrates 10m USGS 3DEP Digital Elevation Models (DEM) with 2025 Annual NLCD Land Cover across 109 Maine Drainage Divide sub-watersheds (845.9 km²) to pinpoint developed and agricultural corridors (NLCD 21–24, 81–82) situated on steep terrain (> 8% slope) where stormwater runoff velocity and sediment transport peak.

Methodology (10m x 10m Raster Map Algebra)

1. Vector Ingestion & CRS Alignment (01_ingest_and_clip.py): Filtered Maine Drainage Divides (MedrdvdPoly.shp) to 109 sub-watersheds around Readfield and the Belgrade Lakes (EPSG:26919), validated geometries, and clipped both raw rasters using rasterio.mask.mask().
2. Terrain Calculus & Risk Classification (02_slope_runoff_algebra.py): Reprojected elevation (bilinear) and 2025 NLCD (nearest) onto a shared 3365 x 4374 px (10m) metric grid (EPSG:26919), computed continuous percent slope via np.gradient(dem_utm, 10, 10), and classified 14.7 million cells into:
	• Class 1 (Moderate Risk): Developed or Agricultural land cover on gentle slopes (≤ 8%)
	• Class 2 (High Risk): Developed or Agricultural land cover on steep slopes (> 8%) — 337,555 pixels (33.76 km²)
3. Zonal Watershed Ranking & Cartography (03_watershed_visualization.py & QGIS 3.44): Rasterized sub-watershed IDs (rasterio.features.rasterize) to quantify high-risk acreage and mean basin slope across all 109 catchments.

Key Quantitative Findings


Sub-Watershed / Lake Basin	Basin Area (km²)	Mean Slope (%)	High-Risk Runoff (>8% Dev/Ag, km²)	High-Risk Basin Share (%)
Messalonskee Lake (Snow Pond — Main)
	65.03	5.84%	3.819 km²	5.87%
Great Pond
	88.85	4.84%	2.553 km²	2.87%
Cobbosseecontee Lake
	50.84	5.21%	2.477 km²	4.87%
Messalonskee Lake (North Tributary)
	29.68	5.42%	1.595 km²	5.37%
Maranacook Lake (3 Tributary Catchments)
	48.72	6.30%–7.65%	3.770 km² combined	6.52%–9.52%

Transformation & Metrology Comparison (EPSG:26919)Export to Sheets
• Steep-Slope Vulnerability in Readfield (Maranacook Lake): While larger basins like Great Pond have greater total area, Maranacook Lake's three tributary catchments exhibit steeper glacial drumlin relief (6.30%–7.65% mean slope), producing the highest proportional high-risk runoff density (6.52%–9.52% of total catchment area).

Repository Contents

• scripts/01_ingest_and_clip.py — Filters Maine Drainage Divides (EPSG:26919) and clips 10m DEM and 2025 NLCD rasters via rasterio.mask.
• scripts/02_slope_runoff_algebra.py — Reprojects grids to a unified 10m UTM canvas, computes np.gradient slope, classifies runoff risk (belgrade_runoff_risk_10m.tif), and exports sub-watershed rankings.
• scripts/03_watershed_visualization.py — Generates a 300-DPI dual-panel choropleth and slope-annotated bar chart (belgrade_runoff_risk_summary.png).
• outputs/belgrade_watershed_runoff_ranking.csv — Full quantitative ranking table across all 109 analyzed sub-watersheds.
• outputs/Belgrade_Lakes_Runoff_Layout.png — Publication cartographic layout over Esri Dark Gray hillshade with 10 km and 100 km UTM coordinate grids.
• JOURNAL.md — Engineering log documenting raster alignment, hillshade Z-factor calibration, and map algebra verification.
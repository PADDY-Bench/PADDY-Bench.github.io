# Data

| File | Contents | Source |
|---|---|---|
| `yield_weather64.csv` | Area, production and yield of Aus, Aman and Boro rice and seasonal weather, 64 districts, 2015-16 to 2023-24. The paper uses `crop = Boro`, `year_end` and `yield_t_ha` | Mendeley Data, 10.17632/h94z4ftts2.1 (BBS yearbooks, CHIRPS, ERA5-Land) |
| `ndvi_modis_64districts_2016_2025.csv` | Peak, mean and integrated NDVI per district, harvest year and mask. 2025 is not used in the paper | Derived from MOD13Q1 v6.1 |
| `modis_part_*.csv` | The same metrics with the NDVI of each 16-day composite. A file holds one or two harvest years, starting with the year in its name. Columns `d-028` to `d+145` give the day of the year relative to January 1 | Derived from MOD13Q1 v6.1 |
| `alphaearth_district.csv` | AlphaEarth embeddings (64 dimensions) averaged over each district, year and mask | Derived from the AlphaEarth Foundations Satellite Embedding dataset, 160 m aggregates |
| `alphaearth_tiles.csv`, `alphaearth_tile_valid.csv` | Tiles that were read, and the share of valid pixels in each tile | Source Cooperative |
| `tessera_points.csv`, `tessera_district.csv` | Sampled Boro patches, and TESSERA v1.1 embeddings (128 dimensions) averaged over the patches of each district | Derived from TESSERA v1.1, Source Cooperative |
| `masks.npz` | Pixels of the MODIS grid with more than half Boro rice (`boro`) or cropland (`crop`) | Derived from Singha et al. (2019) and ESA WorldCover 2021 |
| `adm2.geojson` | District boundaries | geoBoundaries, BGD ADM2 |

## Masks

`none`: every valid pixel. `cropland`: more than half cropland. `boro2017`: more than half Boro rice in 2017.
`hybrid`: Boro 2017 pixels with flooding and green-up in the given season. `pheno`: cropland pixels with flooding and
green-up, which the paper does not use.

## Notes

- Two composites are missing in the source: mid-February 2023 and mid-December of the 2025 season. The combined NDVI
  file fills them with the average of the two neighboring dates.
- Bandarban, Khagrachhari and Rangamati have very few Boro pixels. Their values under the `boro2017` and `hybrid` masks
  rest on as few as 2 pixels.
- The NDVI and embedding files use the spelling of district names in geoBoundaries. The scripts contain the mapping to
  the spelling in the yield file.

from pathlib import Path
import geopandas as gpd
import requests


def get_wa_localities(
    api_localities:str, 
    cache_path: str | Path,
    out_sr: int = 7844,
    timeout: int = 60,
    use_cache: bool = True,
    force_refresh: bool = False,
) -> gpd.GeoDataFrame:
    """
    Fetch Western Australian Localities from the SLIP ArcGIS REST API,
    with optional GeoPackage caching.

    Parameters
    ----------
    out_sr : int
        Output spatial reference WKID. Defaults to EPSG:7844.
    timeout : int
        Request timeout in seconds.
    cache_path : str or Path
        Path to the GeoPackage cache.
    use_cache : bool
        Whether to load and save cached data.
    force_refresh : bool
        Force downloading fresh data, ignoring an existing cache.

    Returns
    -------
    geopandas.GeoDataFrame
        Localities with geometries and attribute columns.
    """
    cache_path = Path(cache_path)

    # 1. Load from cache if available.
    if use_cache and not force_refresh and cache_path.exists():
        localities = gpd.read_file(cache_path)

        # Ensure the cached CRS matches the requested CRS.
        if localities.crs is None:
            raise ValueError(
                f"Cached data has no CRS: {cache_path}"
            )

        if localities.crs.to_epsg() != out_sr:
            localities = localities.to_crs(epsg=out_sr)

        print(f"Loaded localities from cache: {cache_path}")
        return localities

    # 2. Download from the API.
    params = {
        "where": "1=1",
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": out_sr,
        "f": "geojson",
    }

    response = requests.get(
        api_localities,
        params=params,
        timeout=timeout,
    )
    response.raise_for_status()

    data = response.json()

    if data.get("error"):
        raise ValueError(f"ArcGIS API error: {data['error']}")

    if "features" not in data:
        raise ValueError(f"Unexpected API response: {data}")

    localities = gpd.GeoDataFrame.from_features(
        data["features"],
        crs=f"EPSG:{out_sr}",
    )

    # 3. Save to cache.
    if use_cache:
        cache_path.parent.mkdir(parents=True, exist_ok=True)

        localities.to_file(
            cache_path,
            driver="GPKG",
        )

        print(f"Downloaded and cached localities: {cache_path}")
    else:
        print("Downloaded localities (caching disabled).")

    return localities

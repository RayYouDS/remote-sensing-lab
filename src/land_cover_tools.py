import geopandas as gpd
from src.validate_bbox import validate_bbox
import numpy as np
from rasterio.features import geometry_mask
import datetime
import odc.stac

def retrieve_AS_stat(year: int,
                     keep_snapshot: bool,
                     polygons: gpd.GeoDataFrame,
                     catalog,
                     collection,
                     crs="EPSG:7850",
                     resolution:int = 30,
                     dry_run=False,  # Search only, not load
                     verbose = True
                     ):

    if resolution < 30:
        raise ValueError('Maximun resolution for DEA Land Cover is 30m')
    
    start_date = datetime.date(year, 1, 1)
    end_date = datetime.date(year, 12, 31)
    date_range = start_date.isoformat() + '/' + end_date.isoformat()

    # to degree CRS system
    polygons_wgs84 = polygons.to_crs("EPSG:4326")
    # get boundaries
    west, south, east, north = polygons_wgs84.total_bounds
    bbox = [west, south, east,north]

    if not validate_bbox(bbox):
        raise ValueError('BBOX derived from polygons is invalid')

    search_result = catalog.search(
        collections=[collection.id],
        bbox=bbox,
        datetime=date_range
    )

    searched_items = list(search_result.items())

    if not searched_items:
        raise ValueError(f'No Land Cover data found for {year}')

    as_area = None
    snapshot = None
    as_pixel_count = None
    data_coverage = None

    if not dry_run:
        year_landcover_ds = odc.stac.load(
            items=searched_items,
            bands=["level3"],
            geopolygon=polygons_wgs84.geometry.union_all(),
            crs=crs,
            resolution=resolution,
            chunks={"x": 1024, "y": 1024}
        )

        # Extract classification raster
        landcover = year_landcover_ds["level3"]

        # Ensure there is only one spatial classification layer
        if "time" in landcover.dims:
            if landcover.sizes["time"] != 1:
                raise ValueError(
                    "Multiple time slices found. "
                    "Annual compositing is required."
                )
            landcover = landcover.isel(time=0)

        # Retrieve nodata value
        nodata = landcover.odc.nodata

        # Mask pixels outside the study area
        polygons_raster_crs = polygons.to_crs(crs)
        
        inside_polygon = geometry_mask(
            polygons_raster_crs.geometry,
            out_shape=landcover.shape,
            transform=year_landcover_ds.odc.geobox.transform,
            invert=True
        )

        # Identify valid pixels
        data_matrix = landcover.values

        if nodata is not None:
            valid_data_mask = data_matrix != nodata
        else:
            valid_data_mask = ~np.isnan(data_matrix)

        valid_data_mask &= inside_polygon

        # Identify artificial surface pixels
        artificial_surface_mask = (
            (data_matrix == 215) & inside_polygon
        )

        # Calculate statistics
        as_pixel_count = np.count_nonzero(
            artificial_surface_mask
        )

        valid_pixel_count = np.count_nonzero(
            valid_data_mask
        )

        inside_pixel_count = np.count_nonzero(
            inside_polygon
        )

        # Calculate actual pixel area from affine transform
        transform = year_landcover_ds.odc.geobox.transform

        pixel_area = abs(
            transform.a * transform.e -
            transform.b * transform.d
        )

        # Calculate total artificial surface area
        as_area = (
            np.count_nonzero(artificial_surface_mask)
            * pixel_area
        )

        data_coverage = (
            valid_pixel_count / inside_pixel_count * 100
            if inside_pixel_count > 0 else np.nan
        )
        
        if keep_snapshot:
            snapshot = year_landcover_ds

    if verbose:
        msg_1 = f'Found {len(searched_items)} for year {year}'
        if dry_run:
            msg_2 = f'Skipped calculating artificial surface area'
        else:
            msg_2 = f'Artificial surface area of year {year} was {as_area} square meters'

        if not dry_run and keep_snapshot:
            msg_3 = f'Retained snapshot of year {year} in memory'
        else:
            msg_3 = f'Snap was not saved'

        msg = '. '.join([msg_1, msg_2, msg_3])
        print(msg)       

    result = {
                'artificial_surface_area': as_area,
                'artificial_surface_pixel_count': as_pixel_count,
                'data_coverage': data_coverage,
                'snapshot': snapshot
            }
    
    return result
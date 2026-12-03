import math


def validate_bbox(
    bbox: list | tuple,
    allow_antimeridian: bool = False
) -> bool:
    """
    Validate a geographic bounding box.

    Expected format:
    [min_lon (west), min_lat (south), max_lon (east), max_lat (north)]

    Longitude convention:
    [-180, 180]

    When allow_antimeridian=True, min_lon > max_lon
    represents an antimeridian-crossing bbox.
    """

    # 0. Check data structure
    if not isinstance(bbox, (list, tuple)):
        raise TypeError("Bounding Box must be a list or tuple")

    # 1. Check length
    if len(bbox) != 4:
        raise ValueError("bbox must contain exactly four values.")

    # 2. Check numeric types
    if any(
        isinstance(v, bool) or not isinstance(v, (int, float))
        for v in bbox
    ):
        raise TypeError("bbox values must be numeric.")

    # 3. Check finite values
    if not all(math.isfinite(v) for v in bbox):
        raise ValueError("bbox values must be finite.")

    min_lon, min_lat, max_lon, max_lat = bbox

    # 4. Check coordinate ranges
    if not (-180 <= min_lon <= 180 and -180 <= max_lon <= 180):
        raise ValueError("Longitude must be between -180 and 180.")

    if not (-90 <= min_lat <= 90 and -90 <= max_lat <= 90):
        raise ValueError("Latitude must be between -90 and 90.")

    # 5. Check spatial ordering
    if min_lat >= max_lat:
        raise ValueError("min_lat must be smaller than max_lat.")

    # 6. Check longitude ordering
    if min_lon == max_lon:
        raise ValueError("Longitude bounds must not be equal.")

    if min_lon > max_lon and not allow_antimeridian:
        raise ValueError(
            "Antimeridian-crossing bbox is not allowed."
        )

    return True


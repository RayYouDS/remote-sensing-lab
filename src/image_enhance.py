
import numpy as np


def _percentile_stretch_one_dim(
    image_data,
    percentile=(2, 98),
    nodata=None
):
    if not isinstance(image_data, np.ndarray):
        raise TypeError("Image Data must be a NumPy ndarray.")

    if image_data.ndim != 2:
        raise ValueError("Image Data must have shape (H, W).")

    p_lower, p_upper = percentile

    if not (0 <= p_lower < p_upper <= 100):
        raise ValueError("Invalid percentile values.")

    # Identify valid pixels
    valid_mask = np.isfinite(image_data)

    if nodata is not None:
        valid_mask &= image_data != nodata

    if not np.any(valid_mask):
        raise ValueError("No valid pixels available.")

    # Calculate percentile range using valid pixels only
    lower, upper = np.percentile(
        image_data[valid_mask],
        [p_lower, p_upper]
    )

    if upper <= lower:
        raise ValueError("Invalid percentile range.")

    # Normalize
    image_stretched = np.full(
        image_data.shape,
        np.nan,
        dtype=np.float32
    )

    image_stretched[valid_mask] = np.clip(
        (image_data[valid_mask] - lower) / (upper - lower),
        0,
        1
    )

    return image_stretched


def percentile_stretch(
    image_data,
    percentile=(2, 98),
    nodata=None
):

    image_data = np.asarray(image_data, dtype=np.float32)

    if image_data.ndim == 2:

        return _percentile_stretch_one_dim(
            image_data,
            percentile,
            nodata
        )

    elif image_data.ndim == 3 and image_data.shape[-1] == 3:

        image_stretched = np.empty_like(
            image_data,
            dtype=np.float32
        )

        for i in range(3):

            band = image_data[:, :, i]

            band_streched = _percentile_stretch_one_dim(
                    band,
                    percentile,
                    nodata
                )

            image_stretched[:, :, i] = band_streched

        return image_stretched

    else:
        raise ValueError(
            "Image Data must have shape (H, W) or (H, W, 3)."
        )

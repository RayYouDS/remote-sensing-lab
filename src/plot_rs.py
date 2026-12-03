import numpy as np
import matplotlib.pyplot as plt


def plot_rs_image(
    image_data,
    title=None,
    cmap="gray",
    figsize=(5, 4),
    show_ticks=False,
    vmin=None,
    vmax=None,
    extent=None
):
    """
    Visualize a single-band or RGB satellite image.

    Parameters
    ----------
    image_data : np.ndarray
        2D single-band or 3D RGB image.
    title : str, optional
        Plot title.
    cmap : str, optional
        Colormap for single-band images.
    figsize : tuple, optional
        Figure size.
    show_ticks : bool
        Whether to display axis ticks.
    nodata : int or float, optional
        NoData value.
    vmin, vmax : float, optional
        Display range.
    """
    image_data = np.asarray(image_data)

    fig, ax = plt.subplots(figsize=figsize)

    if image_data.ndim == 2:

        render_single_band(
            ax=ax,
            image_data=image_data,
            cmap=cmap,
            title=title,
            vmin=vmin,
            vmax=vmax,
            extent=extent
        )

    elif image_data.ndim == 3 and image_data.shape[-1] == 3:

        render_rgb(
            ax=ax,
            image_data=image_data,
            title=title,
            extent=extent
        )

    else:
        plt.close(fig)
        raise ValueError(
            f"Unsupported image shape: {image_data.shape}. "
            "Expected (H, W) or (H, W, 3)."
        )

    format_axes(ax, show_ticks=show_ticks)

    fig.tight_layout()

    return fig, ax



def render_single_band(
    ax,
    image_data,
    cmap="gray",
    title=None,
    vmin=None,
    vmax=None,
    extent=None
):
    """Render a single-band raster."""

    im = ax.imshow(
        image_data,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        extent=extent
    )

    if title:
        ax.set_title(title)

    return im


def render_rgb(
    ax,
    image_data,
    title=None,
    nodata=None,
    extent=None
):
    """Render an RGB composite."""
    im = ax.imshow(image_data,
                   extent=extent)

    if title:
        ax.set_title(title)

    return im



def format_axes(ax, show_ticks=False):
    """Format Matplotlib Axes."""

    if not show_ticks:
        ax.set_axis_off()

    return ax


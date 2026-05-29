"""Export matplotlib figures to image formats.
Supported: PNG, JPG, SVG, PDF."""
import os
from typing import Optional


SUPPORTED_FORMATS = {
    "png": {"format": "png", "dpi_default": 150},
    "jpg": {"format": "jpg", "dpi_default": 150},
    "jpeg": {"format": "jpg", "dpi_default": 150},
    "svg": {"format": "svg", "dpi_default": None},
    "pdf": {"format": "pdf", "dpi_default": None},
}


def export_figure(fig, filepath: str, fmt: str = None,
                  dpi: Optional[int] = None) -> str:
    """Export a matplotlib figure to an image file."""
    if fmt is None:
        _, ext = os.path.splitext(filepath)
        fmt = ext.lower().lstrip(".")
    fmt = fmt.lower()
    if fmt == "jpeg":
        fmt = "jpg"
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported image format: {fmt}. Supported: {list(SUPPORTED_FORMATS.keys())}")
    info = SUPPORTED_FORMATS[fmt]
    save_kwargs = {"format": info["format"], "bbox_inches": "tight"}
    if dpi is not None:
        save_kwargs["dpi"] = dpi
    elif info["dpi_default"] is not None:
        save_kwargs["dpi"] = info["dpi_default"]
    if fmt == "svg":
        save_kwargs.pop("dpi", None)
    fig.savefig(filepath, **save_kwargs)
    return filepath

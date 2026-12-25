"""Read Sensofar .plux scans.

A .plux file is a zip archive. Two of its parts are used here:
index.xml     -- number of pixels and pixel size
LAYER_0.raw   -- one height in micrometres per pixel, stored row by row
"""

import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass

import numpy as np


@dataclass
class Scan:
    """A height map and its pixel size, all in micrometres."""

    heights: np.ndarray
    pixel_x: float
    pixel_y: float


def read_plux(path):
    """Read the height map of a .plux file.

    Pixels that were not measured are NaN. The rows and columns keep the
    order of the file, which can be mirrored against the printer's stage.
    """
    with zipfile.ZipFile(path) as archive:
        general = ET.fromstring(archive.read("index.xml")).find("GENERAL")
        raw = archive.read("LAYER_0.raw")

    columns = int(general.findtext("IMAGE_SIZE_X"))
    rows = int(general.findtext("IMAGE_SIZE_Y"))
    heights = np.frombuffer(raw, dtype="<f4").reshape(rows, columns)

    # Despite their name, FOV_X and FOV_Y hold the size of one pixel.
    return Scan(
        heights=heights.astype(float),
        pixel_x=float(general.findtext("FOV_X")),
        pixel_y=float(general.findtext("FOV_Y")),
    )

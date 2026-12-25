"""Measure all scans in a folder and save the sizes in a table."""

import csv
from pathlib import Path

from confocal_metrology.levelling import level
from confocal_metrology.reader import read_plux
from confocal_metrology.structures import measure_structures

HEADER = ["scan", "x_um", "y_um", "width_x_um", "width_y_um", "height_um"]


def measure_folder(folder):
    """Return a dictionary with the structures of every .plux file.

    Subfolders are searched too. The keys are the file names without .plux.
    """
    measured = {}
    for path in sorted(Path(folder).rglob("*.plux")):
        scan = read_plux(path)
        measured[path.stem] = measure_structures(scan, level(scan))
    return measured


def write_table(path, measured):
    """Save one row per structure as a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(HEADER)
        for name, structures in measured.items():
            for s in structures:
                sizes = [s.x, s.y, s.width_x, s.width_y, s.height]
                writer.writerow([name, *(f"{size:.3f}" for size in sizes)])

"""Command line: python -m confocal_metrology SCANS OUTPUT --labels LABELS"""

import argparse
from pathlib import Path

from confocal_metrology.chart import draw_chart, heights_by_power, read_labels
from confocal_metrology.table import measure_folder, write_table


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="python -m confocal_metrology")
    parser.add_argument("scans", help="folder with .plux files")
    parser.add_argument("output", type=Path, help="folder for the results")
    parser.add_argument("--labels", help="CSV file with the laser powers")
    options = parser.parse_args(arguments)
    if options.labels and not Path(options.labels).is_file():
        parser.error(f"label file not found: {options.labels}")

    measured = measure_folder(options.scans)
    if not measured:
        parser.error(f"no .plux files found in {options.scans}")
    for name, structures in measured.items():
        print(f"{name}: {len(structures)} structures")

    options.output.mkdir(parents=True, exist_ok=True)
    write_table(options.output / "structures.csv", measured)
    if options.labels:
        heights = heights_by_power(measured, read_labels(options.labels))
        draw_chart(heights, options.output / "height-vs-power.png")


if __name__ == "__main__":
    main()

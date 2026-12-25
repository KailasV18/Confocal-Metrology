"""Command line: python -m confocal_metrology SCANS OUTPUT"""

import argparse
from pathlib import Path

from confocal_metrology.table import measure_folder, write_table


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="python -m confocal_metrology")
    parser.add_argument("scans", help="folder with .plux files")
    parser.add_argument("output", type=Path, help="folder for the results")
    options = parser.parse_args(arguments)

    measured = measure_folder(options.scans)
    if not measured:
        parser.error(f"no .plux files found in {options.scans}")
    for name, structures in measured.items():
        print(f"{name}: {len(structures)} structures")

    options.output.mkdir(parents=True, exist_ok=True)
    write_table(options.output / "structures.csv", measured)


if __name__ == "__main__":
    main()

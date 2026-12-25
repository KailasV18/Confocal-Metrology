# confocal-metrology

Measures the height and width of printed microstructures in Sensofar
`.plux` scans, and shows how the height changes with laser power.

I wrote it for test structures made by two-photon polymerisation, where one
scan often holds dozens of small structures printed with different settings.

![A synthetic scan before and after levelling, and the measured heights](docs/example.png)

The figure uses a synthetic scan with made-up heights. No lab data is
included in this repository.

## Use

    git clone https://github.com/KailasV18/confocal-metrology.git
    cd confocal-metrology
    pip install -e .
    python -m confocal_metrology SCANS RESULTS --labels labels.csv

`SCANS` is a folder with `.plux` files. The command saves two files in the
folder `RESULTS`:

- `structures.csv`: position, width and height of every structure
- `height-vs-power.png`: a line chart, only if you give a label file

The scan does not contain the laser power, so the label file says which
power belongs to the structure at which position:

    scan,x_um,y_um,series,power_mw
    P0001,8.0,6.0,squares,0.2
    P0001,19.0,6.0,squares,0.4

`scan` is the beginning of the file name, and each `series` gets its own
panel in the chart. The positions can be copied from `structures.csv`.

## Method

1. **Read:** the heights and the pixel size are taken from the `.plux` file.
2. **Level:** three random pixels define a plane. Out of 500 such planes, the
   one that most pixels lie on is taken as the glass (RANSAC), refined with a
   least-squares fit and subtracted.
3. **Find:** connected pixels more than 0.3 µm above the glass form a
   structure. A pillar standing on a base is found as a structure of its own.
4. **Measure:** the height is the median of the middle of the structure minus
   the median of the glass around it. The width is taken at half the height.

The tests measure synthetic scans with known sizes. On flat glass, heights must
come back within 10 nm and widths within one pixel:

    pip install -e ".[test]"
    python -m pytest

For roughness values or other file formats, have a look at
[surfalize](https://github.com/fredericjs/surfalize).

## Limits

- The glass must be the largest flat surface in the scan.
- Structures narrower than 1 µm are left out, so thin lines are not measured.
- Structures only slightly higher than 0.3 µm can come out too small.
- Steep walls often have missing pixels, which can make a width slightly
  too small.
- I have checked the results by eye on two scans taken with a 150x
  objective. Other objectives are not tested yet.

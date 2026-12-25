import pytest

from confocal_metrology.chart import draw_chart, heights_by_power, read_labels
from confocal_metrology.structures import Structure

MEASURED = {
    "P0001_sample": [
        Structure(x=5, y=5, width_x=2, width_y=2, height=1.0),
        Structure(x=15, y=5, width_x=2, width_y=2, height=1.2),
    ],
    "P0002_sample": [Structure(x=5, y=5, width_x=2, width_y=2, height=0.8)],
}
LABELS = """scan,x_um,y_um,series,power_mw
P0001,5.2,5.1,squares,0.6
P0001,15,5,squares,0.7
P0002,5,5,squares,0.5
"""


def labels_from(tmp_path, text):
    path = tmp_path / "labels.csv"
    path.write_text(text, encoding="utf-8")
    return read_labels(path)


def test_every_height_gets_its_power(tmp_path):
    heights = heights_by_power(MEASURED, labels_from(tmp_path, LABELS))

    assert heights == {"squares": {0.5: 0.8, 0.6: 1.0, 0.7: 1.2}}


def test_label_without_a_structure_is_an_error(tmp_path):
    labels = labels_from(tmp_path, LABELS + "P0002,40,40,squares,0.4\n")

    with pytest.raises(ValueError, match="x=40"):
        heights_by_power(MEASURED, labels)


def test_chart_is_saved(tmp_path):
    draw_chart({"squares": {0.5: 0.8, 0.6: 1.0}}, tmp_path / "chart.png")

    assert (tmp_path / "chart.png").stat().st_size > 0

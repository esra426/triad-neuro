import numpy as np
import pytest

from triad_neuro import from_annotations, from_stim_channel, matched_baselines
from triad_neuro.events import parse_label


@pytest.mark.parametrize(
    "label, freq",
    [
        ("Photic 10 Hz", 10.0),
        ("PHOTIC-14HZ", 14.0),
        ("IPS 6Hz", 6.0),
        ("Flash 10.5 Hz", 10.5),
        ("fotik 18 hz", 18.0),
        ("photic stim @ 3,5 Hz", 3.5),
        ("20 Hz photic", 20.0),
        ("eyes closed", None),
        ("Hyperventilation", None),
    ],
)
def test_parse_label(label, freq):
    assert parse_label(label) == freq


def test_from_annotations_keeps_only_photic():
    df = from_annotations([30, 0, 10], [10, 5, 10],
                          ["Photic 14 Hz", "Eyes closed", "IPS 6 Hz"])
    assert df.frequency_hz.tolist() == [6.0, 14.0]
    assert (df.source == "annotation").all()


def test_from_stim_channel_detects_blocks():
    sfreq = 500.0
    x = np.zeros(int(60 * sfreq))
    for onset, f in [(5.0, 6.0), (25.0, 12.0)]:
        for k in range(int(10 * f)):
            i = int((onset + k / f) * sfreq)
            x[i:i + 5] = 1.0
    df = from_stim_channel(x, sfreq)
    assert df.frequency_hz.tolist() == [6.0, 12.0]
    assert df.onset.iloc[0] == pytest.approx(5.0, abs=0.01)
    assert df.duration.iloc[1] == pytest.approx(10.0, abs=0.1)


def test_matched_baseline_does_not_overlap_previous_block():
    df = from_annotations([10, 22], [10, 10], ["Photic 6 Hz", "Photic 8 Hz"])
    ev = matched_baselines(df, baseline_dur=5)
    assert ev.baseline_ok.tolist() == [True, False]

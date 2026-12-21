"""Vendor-agnostic harmonisation of intermittent photic stimulation (IPS) events.

Clinical EEG systems store photic sequences differently: free-text annotations
("Photic 10 Hz", "IPS-10HZ", "Flash 10.0Hz"), or a trigger/photic channel with one
pulse per flash. This module converts both into one standard events table.
Stimulation timing is never inferred from the EEG response itself.
"""

from __future__ import annotations

import re

import numpy as np
import pandas as pd

COLUMNS = ["onset", "duration", "frequency_hz", "source", "raw_label"]

_PHOTIC_WORDS = r"(?:photic|ips|flash|stim(?:ulation)?|fotik|lichtreiz|sli)"
_FREQ = r"(\d+(?:[.,]\d+)?)\s*-?\s*hz"
_PATTERN = re.compile(_PHOTIC_WORDS + r"[\s:_\-]*(?:@\s*)?" + _FREQ, re.IGNORECASE)
_PATTERN_REVERSED = re.compile(_FREQ + r"[\s:_\-]*" + _PHOTIC_WORDS, re.IGNORECASE)


def parse_label(label: str) -> float | None:
    """Return the stimulation frequency in a photic annotation label, or None."""
    for pat in (_PATTERN, _PATTERN_REVERSED):
        m = pat.search(label)
        if m:
            return float(m.group(1).replace(",", "."))
    return None


def from_annotations(onsets, durations, descriptions) -> pd.DataFrame:
    """Build the standard events table from annotation triplets.

    Works with ``raw.annotations`` from MNE-Python
    (``from_annotations(a.onset, a.duration, a.description)``).
    Unrecognised labels are ignored, not guessed.
    """
    rows = []
    for on, du, desc in zip(onsets, durations, descriptions):
        f = parse_label(str(desc))
        if f is not None:
            rows.append((float(on), float(du), f, "annotation", str(desc)))
    return pd.DataFrame(rows, columns=COLUMNS).sort_values("onset", ignore_index=True)


def from_stim_channel(signal, sfreq: float, threshold: float | None = None,
                      max_gap: float = 1.0, min_pulses: int = 3) -> pd.DataFrame:
    """Detect photic blocks from a trigger channel with one pulse per flash.

    Rising edges closer than ``max_gap`` seconds belong to the same block; the
    block frequency is 1 / median inter-pulse interval.
    """
    x = np.asarray(signal, dtype=float)
    thr = threshold if threshold is not None else (np.nanmin(x) + np.nanmax(x)) / 2.0
    above = x > thr
    edges = np.flatnonzero(above[1:] & ~above[:-1]) + 1
    rows = []
    if edges.size:
        times = edges / sfreq
        breaks = np.flatnonzero(np.diff(times) > max_gap) + 1
        for block in np.split(times, breaks):
            if block.size < min_pulses:
                continue
            ipi = (block[-1] - block[0]) / (block.size - 1)  # mean inter-pulse interval
            freq = round(1.0 / ipi, 2)
            rows.append((block[0], block[-1] - block[0] + ipi, freq, "stim_channel",
                         f"{block.size} pulses"))
    return pd.DataFrame(rows, columns=COLUMNS)


def matched_baselines(events: pd.DataFrame, baseline_dur: float, gap: float = 0.0,
                      recording_start: float = 0.0) -> pd.DataFrame:
    """Add the matched pre-stimulation baseline window for each block.

    The baseline ends ``gap`` seconds before the block starts and may not overlap
    the previous block. Blocks without enough clean pre-stimulus time get
    ``baseline_ok = False`` instead of a shortened baseline.
    """
    ev = events.sort_values("onset", ignore_index=True).copy()
    prev_end = np.concatenate([[recording_start], (ev.onset + ev.duration).to_numpy()[:-1]])
    ev["baseline_end"] = ev.onset - gap
    ev["baseline_onset"] = ev.baseline_end - baseline_dur
    ev["baseline_ok"] = ev.baseline_onset >= prev_end
    return ev

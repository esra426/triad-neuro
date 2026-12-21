"""Block-wise photic analysis with provenance and BIDS-derivatives-style outputs."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import __version__
from .events import matched_baselines
from .pdri import PDRIConfig, PDRIError, compute_pdri, participant_pdri


def analyze_photic(data: np.ndarray, sfreq: float, events: pd.DataFrame, ch_names: list[str],
                   config: PDRIConfig | None = None) -> tuple[pd.DataFrame, dict]:
    """Compute PDRI for every photic block.

    Returns a long feature table (one row per block x channel x harmonic) and a
    provenance dictionary that records every parameter and every exclusion.
    """
    cfg = config or PDRIConfig()
    ev = matched_baselines(events, baseline_dur=cfg.min_baseline_dur)
    rows, log = [], []
    for i, e in ev.iterrows():
        if not e.baseline_ok:
            log.append({"block": i, "frequency_hz": e.frequency_hz,
                        "reason": "no clean pre-stimulation baseline"})
            continue
        s0, s1 = int(round(e.onset * sfreq)), int(round((e.onset + e.duration) * sfreq))
        b0, b1 = int(round(e.baseline_onset * sfreq)), int(round(e.baseline_end * sfreq))
        if s1 > data.shape[-1] or b0 < 0:
            log.append({"block": i, "frequency_hz": e.frequency_hz,
                        "reason": "block outside recording"})
            continue
        try:
            res = compute_pdri(data[:, s0:s1], data[:, b0:b1], sfreq, e.frequency_hz, cfg)
        except PDRIError as err:
            log.append({"block": i, "frequency_hz": e.frequency_hz, "reason": str(err)})
            continue
        for h, vals in res.items():
            for ch, v in zip(ch_names, vals):
                rows.append({"block": i, "frequency_hz": e.frequency_hz, "harmonic": h,
                             "channel": ch, "pdri_db": float(v)})
    table = pd.DataFrame(rows, columns=["block", "frequency_hz", "harmonic", "channel",
                                        "pdri_db"])
    fund = table[table.harmonic == 1]
    summary = None
    if not fund.empty:
        summary = participant_pdri([g.pdri_db.to_numpy() for _, g in fund.groupby("block")])
    provenance = {
        "software": "triad-neuro",
        "version": __version__,
        "config": cfg.as_dict(),
        "sfreq": sfreq,
        "channels": list(ch_names),
        "n_blocks": int(len(ev)),
        "n_blocks_analysed": int(fund.block.nunique()) if not fund.empty else 0,
        "exclusions": log,
        "participant_pdri_db": summary,
        "aggregation": "median over valid channels and blocks, fundamental only",
    }
    return table, provenance


def write_derivatives(table: pd.DataFrame, provenance: dict, out_dir: str | Path,
                      subject: str = "01", task: str = "photic") -> list[Path]:
    """Write ``sub-<label>_task-<label>_desc-pdri_features.tsv`` and its JSON sidecar."""
    out = Path(out_dir) / f"sub-{subject}" / "eeg"
    out.mkdir(parents=True, exist_ok=True)
    stem = f"sub-{subject}_task-{task}_desc-pdri_features"
    tsv, js = out / f"{stem}.tsv", out / f"{stem}.json"
    table.to_csv(tsv, sep="\t", index=False, na_rep="n/a")
    js.write_text(json.dumps(provenance, indent=2, default=float))
    desc = Path(out_dir) / "dataset_description.json"
    if not desc.exists():
        desc.write_text(json.dumps({
            "Name": "TRIAD-Neuro photic-driving features",
            "BIDSVersion": "1.9.0",
            "DatasetType": "derivative",
            "GeneratedBy": [{"Name": "triad-neuro", "Version": provenance["version"]}],
        }, indent=2))
    return [tsv, js]

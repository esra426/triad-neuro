"""Ground-truth simulation benchmark for photic-driving methods.

Generates multichannel EEG-like data with a known photic response at each
stimulation frequency, so that any estimator can be checked quantitatively
(bias and recovery error). Under the default white-noise background the expected
PDRI of the fundamental is exact by construction.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd


@dataclass
class SimulatedRecording:
    data: np.ndarray  # (n_channels, n_times), volts
    sfreq: float
    ch_names: list[str]
    events: pd.DataFrame  # standard IPS events table
    truth: pd.DataFrame  # expected PDRI per block
    params: dict = field(default_factory=dict)


def amplitude_for_db(target_db: float, noise_sd: float, sfreq: float, half_bw: float) -> float:
    """Sinusoid amplitude giving ``target_db`` over a white-noise band.

    White noise with SD sigma has one-sided PSD 2*sigma^2/sfreq, so the band
    [f - half_bw, f + half_bw] holds P_bg = 4*sigma^2*half_bw/sfreq. A sinusoid of
    amplitude A adds A^2/2, hence A = sqrt(2 * P_bg * (10**(db/10) - 1)).
    """
    p_bg = 4.0 * noise_sd**2 * half_bw / sfreq
    return float(np.sqrt(2.0 * p_bg * (10 ** (target_db / 10.0) - 1.0)))


def simulate_photic_recording(
    stim_freqs=(6.0, 10.0, 14.0, 18.0),
    response_db=6.0,
    harmonic_db=0.0,
    sfreq: float = 250.0,
    block_dur: float = 10.0,
    baseline_dur: float = 10.0,
    noise_sd: float = 10e-6,
    alpha_amp: float = 0.0,
    line_freq: float | None = None,
    line_amp: float = 0.0,
    ch_names=("O1", "Oz", "O2"),
    half_bw: float = 0.5,
    seed: int | None = 0,
) -> SimulatedRecording:
    """Simulate alternating baseline/stimulation blocks with known responses.

    ``response_db`` (scalar or one value per frequency) sets the true PDRI of the
    fundamental relative to the white-noise background; ``harmonic_db`` does the
    same at 2f. Alpha and line noise are present in both baseline and stimulation.
    """
    rng = np.random.default_rng(seed)
    stim_freqs = list(stim_freqs)
    resp = np.broadcast_to(np.asarray(response_db, dtype=float), (len(stim_freqs),))
    n_ch = len(ch_names)
    n_block = int(round(block_dur * sfreq))
    n_base = int(round(baseline_dur * sfreq))
    n_total = len(stim_freqs) * (n_base + n_block)
    t = np.arange(n_total) / sfreq

    data = rng.normal(0.0, noise_sd, size=(n_ch, n_total))
    if alpha_amp:
        data += alpha_amp * np.sin(2 * np.pi * 10.0 * t + rng.uniform(0, 2 * np.pi, (n_ch, 1)))
    if line_freq and line_amp:
        data += line_amp * np.sin(2 * np.pi * line_freq * t)

    ev_rows, truth_rows = [], []
    for i, (f, db) in enumerate(zip(stim_freqs, resp)):
        start = i * (n_base + n_block) + n_base
        seg = slice(start, start + n_block)
        tt = t[seg]
        a1 = amplitude_for_db(db, noise_sd, sfreq, half_bw)
        phase = rng.uniform(0, 2 * np.pi, (n_ch, 1))
        data[:, seg] += a1 * np.sin(2 * np.pi * f * tt + phase)
        if harmonic_db and 2 * f + half_bw < sfreq / 2:
            a2 = amplitude_for_db(harmonic_db, noise_sd, sfreq, half_bw)
            data[:, seg] += a2 * np.sin(2 * np.pi * 2 * f * tt + phase)
        onset = start / sfreq
        ev_rows.append((onset, block_dur, f, "simulation", f"Photic {f:g} Hz"))
        truth_rows.append((f, db, harmonic_db if harmonic_db else np.nan))

    events = pd.DataFrame(ev_rows, columns=["onset", "duration", "frequency_hz", "source",
                                            "raw_label"])
    truth = pd.DataFrame(truth_rows, columns=["frequency_hz", "pdri_true_db", "pdri_h2_true_db"])
    params = dict(sfreq=sfreq, block_dur=block_dur, baseline_dur=baseline_dur,
                  noise_sd=noise_sd, alpha_amp=alpha_amp, line_freq=line_freq,
                  line_amp=line_amp, half_bw=half_bw, seed=seed)
    return SimulatedRecording(data, sfreq, list(ch_names), events, truth, params)

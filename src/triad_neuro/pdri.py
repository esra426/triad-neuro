"""Photic-Driving Response Index (PDRI), reference implementation of spec v0.1.

See ``docs/PDRI_SPEC.md`` for the formal definition. In short, for channel c and
stimulation frequency f::

    PDRI(c, f) = 10 * log10((P_stim(c, f) + eps) / (P_base(c, f) + eps))

where P is Welch PSD power integrated over [f - half_bw, f + half_bw], computed
with identical settings in the stimulation block and in its matched baseline.
Harmonics (h * f, h >= 2) are computed the same way and reported separately.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
from scipy.integrate import trapezoid
from scipy.signal import welch

SPEC_VERSION = "0.1"


class PDRIError(ValueError):
    """Raised when a PDRI cannot be computed safely."""


@dataclass(frozen=True)
class PDRIConfig:
    """Parameters of the PDRI; all values are recorded in the output provenance."""

    half_bw: float = 0.5  # Hz, half-width of the integration band
    seg_dur: float = 4.0  # s, Welch segment length (frequency resolution = 1 / seg_dur)
    overlap: float = 0.5  # fraction of Welch segment overlap
    window: str = "hann"
    eps: float = 1e-14  # V^2, strictly positive numerical power floor
    harmonics: tuple[int, ...] = (1, 2)  # 1 = fundamental
    min_baseline_dur: float = 4.0  # s

    def as_dict(self) -> dict:
        d = asdict(self)
        d["harmonics"] = list(self.harmonics)
        d["spec_version"] = SPEC_VERSION
        return d


def _psd(data: np.ndarray, sfreq: float, cfg: PDRIConfig) -> tuple[np.ndarray, np.ndarray]:
    nperseg = int(round(cfg.seg_dur * sfreq))
    if data.shape[-1] < nperseg:
        raise PDRIError(
            f"Segment has {data.shape[-1] / sfreq:.2f} s; at least {cfg.seg_dur:.2f} s "
            "is needed for one Welch segment."
        )
    noverlap = int(round(nperseg * cfg.overlap))
    return welch(data, fs=sfreq, window=cfg.window, nperseg=nperseg, noverlap=noverlap,
                 axis=-1, scaling="density")


def band_power(freqs: np.ndarray, psd: np.ndarray, center: float, half_bw: float) -> np.ndarray:
    """Integrate a PSD (last axis) over [center - half_bw, center + half_bw]."""
    mask = (freqs >= center - half_bw) & (freqs <= center + half_bw)
    if mask.sum() < 2:
        raise PDRIError(
            f"Only {mask.sum()} frequency bin(s) fall in {center:g} ± {half_bw:g} Hz; "
            "increase seg_dur or half_bw."
        )
    return trapezoid(psd[..., mask], freqs[mask], axis=-1)


def compute_pdri(stim: np.ndarray, baseline: np.ndarray, sfreq: float, stim_freq: float,
                 config: PDRIConfig | None = None) -> dict[int, np.ndarray]:
    """Compute channel-wise PDRI (dB) for one stimulation block.

    Parameters
    ----------
    stim, baseline : array, shape (n_channels, n_times)
        EEG in volts during the stimulation block and its matched baseline.
    sfreq : float
        Sampling frequency in Hz.
    stim_freq : float
        Documented stimulation frequency in Hz (never inferred from the EEG).
    config : PDRIConfig, optional

    Returns
    -------
    dict
        Maps harmonic number h to an array of PDRI values (dB), one per channel.
    """
    cfg = config or PDRIConfig()
    stim = np.atleast_2d(np.asarray(stim, dtype=float))
    baseline = np.atleast_2d(np.asarray(baseline, dtype=float))
    if stim.shape[0] != baseline.shape[0]:
        raise PDRIError("Stimulation and baseline must have the same channels.")
    if not np.isfinite(stim_freq) or stim_freq <= 0:
        raise PDRIError("A positive, documented stimulation frequency is required.")
    if baseline.shape[-1] / sfreq < cfg.min_baseline_dur:
        raise PDRIError(
            f"Baseline is {baseline.shape[-1] / sfreq:.2f} s; minimum is "
            f"{cfg.min_baseline_dur:.2f} s."
        )
    if cfg.half_bw < 1.0 / cfg.seg_dur:
        raise PDRIError("Frequency resolution (1/seg_dur) is coarser than half_bw.")

    f_s, p_s = _psd(stim, sfreq, cfg)
    f_b, p_b = _psd(baseline, sfreq, cfg)
    nyquist = sfreq / 2.0
    out: dict[int, np.ndarray] = {}
    for h in cfg.harmonics:
        center = h * stim_freq
        if center + cfg.half_bw >= nyquist:
            continue  # harmonic not representable; omitted, not set to zero
        ps = band_power(f_s, p_s, center, cfg.half_bw)
        pb = band_power(f_b, p_b, center, cfg.half_bw)
        out[h] = 10.0 * np.log10((ps + cfg.eps) / (pb + cfg.eps))
    return out


def participant_pdri(block_values: list[np.ndarray],
                     valid: list[np.ndarray] | None = None) -> float:
    """Participant-level PDRI: median over valid channels and stimulation blocks."""
    values = []
    for i, v in enumerate(block_values):
        v = np.asarray(v, dtype=float)
        keep = np.isfinite(v)
        if valid is not None:
            keep &= np.asarray(valid[i], dtype=bool)
        values.append(v[keep])
    pooled = np.concatenate(values) if values else np.array([])
    if pooled.size == 0:
        raise PDRIError("No valid channel-block values to aggregate.")
    return float(np.median(pooled))

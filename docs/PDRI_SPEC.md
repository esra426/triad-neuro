# PDRI specification, version 0.1

The Photic-Driving Response Index (PDRI) measures how much EEG power at a documented
photic stimulation frequency rises during stimulation compared with a matched
pre-stimulation baseline. It is a research feature, not a diagnostic biomarker.
`triad_neuro.pdri` is the reference implementation; every output records `spec_version`.

## Definition

For channel *c* and stimulation frequency *f*:

```
P_state(c, f) = ∫ PSD_state(c, ν) dν   over ν ∈ [f − Δf, f + Δf],   state ∈ {stim, base}

PDRI(c, f) = 10 · log10( (P_stim(c, f) + ε) / (P_base(c, f) + ε) )     [dB]
```

Harmonic *h* (h ≥ 2) uses the same formula centred on *h·f* and is reported separately.
It is never merged into the fundamental.

## Fixed rules

| Element | Rule (default) |
| --- | --- |
| Spectral estimator | Welch, Hann window, 50% overlap, density scaling; identical settings for stimulation and baseline |
| Segment length | 4 s (0.25 Hz resolution) |
| Integration band | f ± 0.5 Hz, trapezoidal integration |
| Power floor ε | 1e-14 V², strictly positive, same units as P |
| Baseline | Eyes-open segment immediately before each block, ≥ 4 s, not overlapping the previous block |
| Channel summary | Median over valid posterior channels and valid blocks (fundamental only) |
| Stimulation timing | From annotations, event markers or a stimulation channel only; never inferred from the EEG |

## Refusals (no value is produced)

- Stimulation frequency missing, non-finite or non-positive
- Baseline shorter than the minimum, or overlapping the previous block
- Frequency resolution (1 / segment length) coarser than Δf, or fewer than two bins in the band
- Harmonic band reaching the Nyquist frequency (harmonic omitted, not set to zero)

Each refusal is written to the exclusion log in the output provenance.

## Verification

The simulation benchmark (`triad_neuro.simulate`) injects sinusoidal responses of known
size into a white-noise background, where the expected PDRI is exact. With 20 s blocks
and the defaults above, mean bias across ten replicates was within ±0.4 dB for injected
responses of 3–12 dB at 6–18 Hz. Shorter clinical blocks increase variance; this is a
known limitation to quantify on real IPS recordings.

## Open questions for v0.2

- Default posterior channel set for common clinical montages
- Power floor from measured amplifier noise when available
- Optional flash-locked phase measures, only with verified hardware synchronisation

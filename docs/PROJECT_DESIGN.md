# Project design (initial)

This document records the intended boundaries of the first development phase. It is a design note, not a description of implemented functionality.

## Proposed processing stages

1. Read EEG recordings using MNE-supported readers.
2. Normalize and validate channel metadata and event descriptions.
3. Generate a quality-control summary and a transparent exclusion log.
4. Extract resting-state spectral features from explicitly defined segments.
5. Quantify frequency-specific responses during photic stimulation against a matched prestimulation baseline.
6. Export feature tables, processing parameters, and a concise report.

## Event provenance

Photic-stimulation intervals must be traceable to annotations, event markers, or a documented stimulation channel. The software must not silently infer stimulation timing from EEG response peaks.

## Photic-driving feature

For a stimulation frequency, estimate spectral power in a configurable frequency neighbourhood around the fundamental and, where specified, its harmonics. Compare stimulation and baseline power using:

`PDRI (dB) = 10 × log10(P_stim / P_baseline)`

The implementation must define the spectral estimator, windowing, frequency tolerance, baseline selection, channel aggregation, and handling of zero or invalid power estimates. Fundamental and harmonic estimates should remain separately inspectable.

## Validation plan

- Unit tests using simulated signals with known frequencies and amplitudes.
- Resting-state feature tests using an appropriate public resting-state dataset.
- Frequency-specific response tests using suitable public tagged-stimulation/SSVEP data, with an explicit statement that this is technical validation and not clinical IPS validation.
- Tests for missing event metadata, short baselines, discontinuities, and insufficient frequency resolution.

## Out of scope for the initial version

Clinical diagnosis, ET-versus-TD-PD classification, machine-learning classifiers, and optional EOG/voice-tremor analyses.

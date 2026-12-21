# TRIAD-Neuro

[![CI](https://github.com/esra426/triad-neuro/actions/workflows/ci.yml/badge.svg)](https://github.com/esra426/triad-neuro/actions/workflows/ci.yml)

**An open, ground-truth-validated MNE-Python toolbox for standardised photic-driving quantification in clinical EEG.**

Intermittent photic stimulation (IPS) is recorded in almost every clinical EEG, yet the photic-driving response is still reported visually. TRIAD-Neuro makes it measurable in the same way in every laboratory. The name reflects the three signals in one routine, task-free recording: resting EEG, photic response and ocular (EOG) activity.

## What is new

1. **A formal, versioned PDRI specification** with a reference implementation ([docs/PDRI_SPEC.md](docs/PDRI_SPEC.md)).
2. **A vendor-agnostic IPS event harmoniser** that turns free-text photic annotations or a trigger channel into one standard events table.
3. **A ground-truth simulation benchmark** with known responses, so every estimator is checked quantitatively.
4. **BIDS-derivatives outputs** with full parameter provenance and an exclusion log.

The project is being designed around [MNE-Python](https://mne.tools/) and, where appropriate, [MNE-BIDS](https://mne.tools/mne-bids/). It is not a diagnostic system and is not intended to provide clinical decision support.

## Planned scope

The initial development scope is deliberately limited to:

1. **Input and event handling** — reading supported EEG formats through MNE and handling photic-stimulation intervals supplied through annotations, event markers, or a documented stimulation channel.
2. **Quality control** — summarizing recording duration, sampling frequency, channel information, discontinuities, and analysis exclusions.
3. **Resting-state spectral features** — configurable band-power estimates and individual alpha peak frequency. Alpha reactivity will only be evaluated when suitable eyes-open/eyes-closed segments are available.
4. **Photic-driving response quantification** — estimating power around stimulation frequencies and configurable harmonics, relative to a matched prestimulation baseline.
5. **Reproducible outputs** — machine-readable feature tables, processing metadata, and a concise report.

The proposed Photic-Driving Response Index (PDRI) is:

\[
\mathrm{PDRI\ (dB)} = 10\log_{10}\left(\frac{P_{\mathrm{stim}}}{P_{\mathrm{baseline}}}\right)
\]

Its implementation will document the spectral estimator, frequency tolerance, analysis windows, channel selection, harmonic handling, and aggregation rules. Fundamental-frequency and harmonic results will initially be reported separately. The measure is a research feature, not a validated diagnostic biomarker.

## Scientific boundaries

- The software will not claim to distinguish essential tremor from tremor-dominant Parkinson's disease.
- A frequency-tagged/SSVEP dataset may be useful for technical testing of frequency-specific response estimation, but it is not automatically equivalent to clinical intermittent-photic-stimulation data.
- Resting-state datasets can validate resting-state spectral functions, but cannot validate photic-driving functions.
- No identifiable patient data are required for software development. Simulated signals and suitable public datasets will be used for testing where licensing and data-use terms permit.

## Development status

**Status: pre-alpha (v0.1.0).**

| Component | Status |
| --- | --- |
| IPS event harmoniser (annotations, stimulation channel, matched baselines) | Implemented, tested |
| PDRI computation with refusals and harmonics | Implemented, tested |
| Simulation benchmark | Implemented, tested |
| Block-wise pipeline and BIDS-derivatives TSV/JSON export | Implemented, tested |
| MNE `Raw` / EEG-BIDS readers and quality control | Planned |
| Resting spectral features (band power, alpha peak, reactivity) | Planned |
| HTML report, Sphinx documentation | Planned |
| EOG blink features | Planned (secondary) |

Validation so far is technical, on simulated data. No clinical validation has been done.

## Quick start

```bash
python examples/simulate_pdri.py
```

```python
from triad_neuro import from_annotations, analyze_photic, write_derivatives

events = from_annotations(raw.annotations.onset, raw.annotations.duration,
                          raw.annotations.description)
picks = ["O1", "Oz", "O2"]
table, provenance = analyze_photic(raw.get_data(picks=picks), raw.info["sfreq"],
                                   events, picks)
write_derivatives(table, provenance, "derivatives", subject="01")
```

## Installation

The package is not yet published. For development, clone the repository and install it in editable mode:

```bash
git clone https://github.com/esra426/triad-neuro.git
cd triad-neuro
python -m pip install -e ".[dev]"
```

## Current repository layout

```text
src/triad_neuro/   Python package (events, pdri, simulate, pipeline)
tests/             Automated tests
examples/          Runnable examples
docs/              PDRI specification and design notes
```

## Contributing

Contributions and discussion are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. For substantial changes, open an issue first to discuss the proposed approach.

## Licence

BSD 3-Clause License. See [LICENSE](LICENSE).

## Citation

A formal citation will be provided when a citable release is available. Until then, please cite the repository URL and the version or commit used.

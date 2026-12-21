# TRIAD-Neuro

**An open-source MNE-Python workflow for reproducible resting-state EEG and photic-driving analysis.**

TRIAD-Neuro is an early-stage research software project intended to make selected EEG preprocessing, quality-control, spectral-feature extraction, and photic-driving response measurements more transparent and reproducible.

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

**Status: project scaffold / design stage.** The analysis pipeline, API, validation datasets, and report format are not yet implemented. Planned features are not yet available as working functionality.

## Installation

The package is not yet published. For development, clone the repository and install it in editable mode:

```bash
git clone https://github.com/esra426/triad-neuro.git
cd triad-neuro
python -m pip install -e ".[dev]"
```

## Current repository layout

```text
src/triad_neuro/   Python package
tests/             Automated tests
docs/              Design and user documentation (planned)
```

## Contributing

Contributions and discussion are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. For substantial changes, open an issue first to discuss the proposed approach.

## Licence

BSD 3-Clause License. See [LICENSE](LICENSE).

## Citation

A formal citation will be provided when a citable release is available. Until then, please cite the repository URL and the version or commit used.

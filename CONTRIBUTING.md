# Contributing to TRIAD-Neuro

Thank you for your interest in contributing.

## Before you start

- Open an issue to discuss substantial features or changes before starting implementation.
- Keep contributions focused and explain the scientific or engineering rationale.
- Do not commit identifiable, confidential, or otherwise restricted clinical data.
- Do not present exploratory features as clinically validated or diagnostic.

## Development setup

```bash
git clone https://github.com/esra426/triad-neuro.git
cd triad-neuro
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

## Code and scientific expectations

- Prefer small, testable functions with clear inputs and outputs.
- Document units, frequency bands, windows, baselines, and defaults.
- Make analysis parameters explicit; avoid hidden preprocessing choices.
- Include tests for edge cases such as missing event markers, insufficient baseline duration, and inadequate frequency resolution.
- Use simulated signals with known properties for algorithmic tests.
- Distinguish technical validation from clinical validation.
- Do not add a diagnostic classifier or clinical claim without a separately justified and reviewed scope.

## Pull requests

A pull request should describe the change, rationale, tests performed, and any limitations. Add or update documentation when user-visible behavior or scientific interpretation changes.

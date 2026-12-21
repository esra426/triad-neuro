import numpy as np
import pytest

from triad_neuro import (
    PDRIConfig,
    PDRIError,
    analyze_photic,
    compute_pdri,
    participant_pdri,
    simulate_photic_recording,
)


@pytest.mark.parametrize("target", [3.0, 6.0, 12.0])
def test_pdri_recovers_known_response(target):
    rec = simulate_photic_recording(stim_freqs=(10.0,), response_db=target, block_dur=30,
                                    baseline_dur=30, seed=1)
    table, prov = analyze_photic(rec.data, rec.sfreq, rec.events, rec.ch_names,
                                 PDRIConfig(min_baseline_dur=30))
    est = table[table.harmonic == 1].pdri_db.median()
    assert abs(est - target) < 1.0
    assert prov["participant_pdri_db"] == pytest.approx(est)


def test_no_response_gives_near_zero():
    rng = np.random.default_rng(0)
    x = rng.normal(0, 10e-6, (3, 250 * 30))
    y = rng.normal(0, 10e-6, (3, 250 * 30))
    res = compute_pdri(x, y, 250.0, 10.0)
    assert np.all(np.abs(res[1]) < 1.5)


def test_harmonic_reported_separately():
    rec = simulate_photic_recording(stim_freqs=(8.0,), response_db=6, harmonic_db=6,
                                    block_dur=30, baseline_dur=30, seed=2)
    table, _ = analyze_photic(rec.data, rec.sfreq, rec.events, rec.ch_names,
                              PDRIConfig(min_baseline_dur=30))
    assert set(table.harmonic) == {1, 2}
    assert abs(table[table.harmonic == 2].pdri_db.median() - 6) < 1.5


def test_harmonic_above_nyquist_is_omitted():
    x = np.random.default_rng(0).normal(0, 1e-5, (1, 100 * 20))
    res = compute_pdri(x, x, 100.0, 30.0, PDRIConfig(harmonics=(1, 2)))
    assert 1 in res and 2 not in res


def test_short_baseline_refused():
    x = np.zeros((1, 250 * 10))
    with pytest.raises(PDRIError, match="Baseline"):
        compute_pdri(x, x[:, :250], 250.0, 10.0)


def test_missing_frequency_refused():
    x = np.zeros((1, 250 * 10))
    with pytest.raises(PDRIError, match="frequency"):
        compute_pdri(x, x, 250.0, float("nan"))


def test_coarse_resolution_refused():
    x = np.zeros((1, 250 * 10))
    with pytest.raises(PDRIError, match="resolution"):
        compute_pdri(x, x, 250.0, 10.0, PDRIConfig(seg_dur=1.0, half_bw=0.5, min_baseline_dur=1.0))


def test_participant_median_respects_validity():
    vals = [np.array([1.0, 2.0, 100.0]), np.array([3.0, np.nan, 4.0])]
    valid = [np.array([True, True, False]), np.array([True, True, True])]
    assert participant_pdri(vals, valid) == pytest.approx(2.5)


def test_block_without_baseline_is_logged():
    rec = simulate_photic_recording(stim_freqs=(10.0,), block_dur=10, baseline_dur=2, seed=3)
    table, prov = analyze_photic(rec.data, rec.sfreq, rec.events, rec.ch_names)
    assert table.empty
    assert prov["exclusions"][0]["reason"] == "no clean pre-stimulation baseline"

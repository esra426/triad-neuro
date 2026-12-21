"""Runnable example: recover known photic responses from simulated EEG.

    python examples/simulate_pdri.py

Simulates four photic blocks (6, 10, 14, 18 Hz) with true PDRI values of
3, 6, 9 and 12 dB, computes the PDRI with TRIAD-Neuro, compares estimates with
ground truth and writes BIDS-derivatives-style outputs to ``derivatives/``.
"""

from triad_neuro import PDRIConfig, analyze_photic, simulate_photic_recording, write_derivatives

rec = simulate_photic_recording(stim_freqs=(6, 10, 14, 18), response_db=(3, 6, 9, 12),
                                harmonic_db=3, block_dur=20, baseline_dur=20, seed=42)
cfg = PDRIConfig(min_baseline_dur=20)
table, prov = analyze_photic(rec.data, rec.sfreq, rec.events, rec.ch_names, cfg)

est = (table[table.harmonic == 1].groupby("frequency_hz").pdri_db.median()
       .rename("pdri_est_db").reset_index())
cmp = rec.truth.merge(est, on="frequency_hz")
cmp["error_db"] = cmp.pdri_est_db - cmp.pdri_true_db
cols = ["frequency_hz", "pdri_true_db", "pdri_est_db", "error_db"]
print(cmp[cols].round(2).to_string(index=False))
print(f"\nParticipant-level PDRI: {prov['participant_pdri_db']:.2f} dB")
print(f"Exclusions: {prov['exclusions'] or 'none'}")

for path in write_derivatives(table, prov, "derivatives"):
    print("wrote", path)

"""TRIAD-Neuro: reproducible EEG photic-driving analysis built around MNE-Python."""

__version__ = "0.1.0"

from .events import from_annotations, from_stim_channel, matched_baselines  # noqa: E402
from .pdri import PDRIConfig, PDRIError, compute_pdri, participant_pdri  # noqa: E402
from .pipeline import analyze_photic, write_derivatives  # noqa: E402
from .simulate import simulate_photic_recording  # noqa: E402

__all__ = [
    "__version__",
    "PDRIConfig",
    "PDRIError",
    "analyze_photic",
    "compute_pdri",
    "from_annotations",
    "from_stim_channel",
    "matched_baselines",
    "participant_pdri",
    "simulate_photic_recording",
    "write_derivatives",
]

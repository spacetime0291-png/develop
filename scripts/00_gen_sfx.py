"""Step 00: Generate clean, soft, modern tactile micro-SFX WAVs into assets_audio/."""

from __future__ import annotations

from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SFX_DIR = PROJECT_ROOT / "assets_audio"
SR = 44100


def _normalize_peak(audio: np.ndarray, peak_db: float = -3.0) -> np.ndarray:
    peak = float(np.max(np.abs(audio)))
    if peak <= 1e-9:
        return audio
    target = 10.0 ** (peak_db / 20.0)
    return (audio * (target / peak)).astype(np.float32)


def _fade_edges(audio: np.ndarray, fade_in_ms: float = 8.0, fade_out_ms: float = 20.0) -> np.ndarray:
    out = audio.copy()
    n_in = min(len(out) // 3, int(SR * fade_in_ms / 1000.0))
    n_out = min(len(out) // 2, int(SR * fade_out_ms / 1000.0))
    if n_in > 0:
        out[:n_in] *= np.linspace(0.0, 1.0, n_in) ** 1.5
    if n_out > 0:
        out[-n_out:] *= np.linspace(1.0, 0.0, n_out) ** 1.5
    return out


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    """Generate smooth pink-like noise via Paul Kellet's Voss-McCartney approximation."""
    white = rng.standard_normal(n)
    b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
    pink = np.zeros(n, dtype=np.float64)
    for i, w in enumerate(white):
        b0 = 0.99886 * b0 + w * 0.0555179
        b1 = 0.99332 * b1 + w * 0.0750759
        b2 = 0.96900 * b2 + w * 0.1538520
        b3 = 0.86650 * b3 + w * 0.3104856
        b4 = 0.55000 * b4 + w * 0.5329522
        b5 = -0.7616 * b5 - w * 0.0168980
        pink[i] = b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362
        b6 = w * 0.115926
    return pink / (np.max(np.abs(pink)) + 1e-9)


def gen_whoosh_soft(rng: np.random.Generator) -> np.ndarray:
    """~0.28s soft filtered pink-noise air sweep for camera/beat transitions."""
    dur = 0.28
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    noise = _pink_noise(n, rng)
    sos_low = butter(2, 1600.0, btype="low", fs=SR, output="sos")
    sos_high = butter(2, 260.0, btype="high", fs=SR, output="sos")
    shaped = sosfilt(sos_low, sosfilt(sos_high, noise))
    # Smooth bell envelope peaking slightly before midpoint
    env = np.sin(np.pi * (t / dur)) ** 1.6
    # Subtle warm sub-air sine swell
    swell = 0.18 * np.sin(2 * np.pi * (140.0 + 180.0 * (t / dur)) * t)
    audio = (shaped * 0.82 + swell) * env
    return _normalize_peak(_fade_edges(audio, 15.0, 45.0), -6.0)


def gen_pop_soft() -> np.ndarray:
    """~0.10s clean modern sine-pitch pop (320Hz -> 620Hz) for icon/node/option reveal."""
    dur = 0.10
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Smooth exponential pitch glide 320Hz -> 620Hz
    f0, f1 = 320.0, 620.0
    k = np.log(f1 / f0) / dur
    phase = 2.0 * np.pi * f0 * (np.exp(k * t) - 1.0) / k
    body = np.sin(phase) + 0.18 * np.sin(2.0 * phase)
    env = np.exp(-t / 0.026) * np.minimum(1.0, t / 0.004)
    return _normalize_peak(_fade_edges(body * env, 2.0, 18.0), -5.0)


def gen_marker_swipe(rng: np.random.Generator) -> np.ndarray:
    """~0.22s soft paper-brush texture for yellow highlighter sweep."""
    dur = 0.22
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    noise = _pink_noise(n, rng)
    # Band-pass around warm paper-brush range (700Hz - 2400Hz) so it is never harsh
    sos = butter(2, [700.0, 2400.0], btype="bandpass", fs=SR, output="sos")
    brush = sosfilt(sos, noise)
    # Subtle resonant body
    warm = 0.15 * np.sin(2 * np.pi * 420.0 * t) * np.exp(-t / 0.08)
    env = (np.sin(np.pi * (t / dur)) ** 0.9) * (0.75 + 0.25 * np.sin(2 * np.pi * 24.0 * t))
    audio = brush * env * 0.85 + warm
    return _normalize_peak(_fade_edges(audio, 10.0, 35.0), -7.0)


def gen_cross_thud(rng: np.random.Generator) -> np.ndarray:
    """~0.18s muted low thud + brief soft scratch for strikethrough / wrong option."""
    dur = 0.18
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Muted pitch drop 155Hz -> 62Hz
    freq = 62.0 + 93.0 * np.exp(-t / 0.032)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    thud = np.sin(phase) * np.exp(-t / 0.048)
    # Soft damped scratch
    noise = _pink_noise(n, rng)
    sos = butter(2, [450.0, 1500.0], btype="bandpass", fs=SR, output="sos")
    scratch = sosfilt(sos, noise) * np.exp(-t / 0.038) * 0.32
    audio = thud * 0.85 + scratch
    return _normalize_peak(_fade_edges(audio, 3.0, 30.0), -5.0)


def gen_chime_correct() -> np.ndarray:
    """~0.45s warm harmonic major-third bell chime for quiz reveal."""
    dur = 0.45
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    # Warm C5 (523.25Hz) -> E5 (659.25Hz) soft Rhodes-like bell
    t_second = np.maximum(0.0, t - 0.075)
    m_second = (t >= 0.075).astype(np.float64)

    n1 = (
        np.sin(2 * np.pi * 523.25 * t) * np.exp(-t / 0.16)
        + 0.22 * np.sin(2 * np.pi * 1046.50 * t) * np.exp(-t / 0.07)
    ) * np.minimum(1.0, t / 0.006)

    n2 = (
        np.sin(2 * np.pi * 659.25 * t_second) * np.exp(-t_second / 0.22)
        + 0.20 * np.sin(2 * np.pi * 1318.50 * t_second) * np.exp(-t_second / 0.09)
        + 0.12 * np.sin(2 * np.pi * 783.99 * t_second) * np.exp(-t_second / 0.18)
    ) * m_second * np.minimum(1.0, t_second / 0.006)

    audio = 0.55 * n1 + 0.72 * n2
    return _normalize_peak(_fade_edges(audio, 4.0, 60.0), -4.5)


def gen_tick_soft() -> np.ndarray:
    """~0.065s clean soft tactile metronome/woodblock tick for quiz countdown."""
    dur = 0.065
    n = int(SR * dur)
    t = np.linspace(0.0, dur, n, endpoint=False)
    body = (
        np.sin(2.0 * np.pi * 880.0 * t) * np.exp(-t / 0.011)
        + 0.35 * np.sin(2.0 * np.pi * 1760.0 * t) * np.exp(-t / 0.006)
    )
    attack = np.minimum(1.0, t / 0.002)
    return _normalize_peak(_fade_edges(body * attack, 1.5, 14.0), -6.0)


def main() -> int:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    assets: dict[str, np.ndarray] = {
        "sfx_whoosh.wav": gen_whoosh_soft(rng),
        "sfx_pop.wav": gen_pop_soft(),
        "sfx_swipe.wav": gen_marker_swipe(rng),
        "sfx_cross.wav": gen_cross_thud(rng),
        "sfx_chime.wav": gen_chime_correct(),
        "sfx_tick.wav": gen_tick_soft(),
    }

    for fname, samples in assets.items():
        out_path = SFX_DIR / fname
        sf.write(str(out_path), samples, SR, subtype="PCM_16")
        dur_ms = len(samples) / SR * 1000.0
        print(f"[SFX] {out_path.name} | {dur_ms:.0f} ms | {out_path.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

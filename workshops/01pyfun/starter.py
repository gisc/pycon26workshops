"""
Workshop Starter: Rhythm + Debate
Goal: Learn variables, lists, loops, conditionals, and functions

How to run:
- From project root: `python workshops/01pyfun/starter.py`

Students: narrate your intent before typing. Use claim-reason-evidence.
"""

# Audio settings (cross-platform, standard library only)
import time
import sys
import os
import math
import wave
import struct
import tempfile
import subprocess
try:
    import winsound  # Windows only
    _AUDIO_AVAILABLE_WIN = True
except Exception:
    winsound = None
    _AUDIO_AVAILABLE_WIN = False

enable_audio = True    # set to False to disable sound
bpm = 120              # beats per minute for playback
_SR = 44100            # sample rate for synthesized tones

def _synth_sine(freq_hz: float, dur_ms: int, volume: float = 0.3, sr: int = _SR) -> bytes:
    n_samples = max(1, int(sr * (dur_ms / 1000.0)))
    frames = bytearray()
    for i in range(n_samples):
        t = i / sr
        sample = int(volume * 32767 * math.sin(2 * math.pi * freq_hz * t))
        frames += struct.pack('<h', sample)
    return bytes(frames)

def _play_wave_bytes(frames: bytes, sr: int = _SR):
    # Write frames to a temporary WAV and play via platform tool
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as tmp:
        tmp_path = tmp.name
        with wave.open(tmp, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(frames)
    try:
        if sys.platform == 'darwin':
            subprocess.run(['afplay', tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        elif sys.platform.startswith('linux'):
            # Best-effort: try aplay or paplay
            played = False
            for cmd in (['aplay', tmp_path], ['paplay', tmp_path]):
                try:
                    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    played = True
                    break
                except Exception:
                    continue
            if not played:
                # fallback to sleep for duration
                duration_sec = len(frames) / (2 * _SR)
                time.sleep(duration_sec)
        else:
            # Unknown platform: sleep for duration
            duration_sec = len(frames) / (2 * _SR)
            time.sleep(duration_sec)
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

def _clamp_freq(freq: float) -> int:
    return max(37, min(32767, int(round(freq))))

def play_tone(freq_hz: float, dur_ms: int):
    if not enable_audio:
        return
    if sys.platform.startswith('win') and _AUDIO_AVAILABLE_WIN and winsound is not None:
        winsound.Beep(_clamp_freq(freq_hz), max(20, int(dur_ms)))
    else:
        frames = _synth_sine(freq_hz, int(dur_ms))
        _play_wave_bytes(frames, _SR)

# Global settings (students can change these)
tempo = 8             # beats per measure (e.g., 4, 8, 16)
accent_every = 4      # accent every Nth beat (e.g., 3 or 4)
hit_symbol = "X"      # normal beat
rest_symbol = "-"     # rest beat
accent_symbol = "!"   # accented beat


def make_measure(length, pattern=None):
    """
    Returns a list representing a measure of beats.
    If pattern is given (list of symbols), it repeats/trim to 'length'.
    Otherwise creates a simple alternating pattern.
    """
    measure = []
    if pattern is None:
        # Simple alternating hit/rest starter pattern
        for i in range(length):
            measure.append(hit_symbol if i % 2 == 0 else rest_symbol)
    else:
        # Normalize pattern to given length
        for i in range(length):
            measure.append(pattern[i % len(pattern)])
    return measure


def accent_every_n(measure, n):
    """
    Applies an accent on every nth beat. Returns a new list.
    Example: n=4 will accent beats 4, 8, 12...
    """
    accented = []
    for i, beat in enumerate(measure, start=1):
        if i % n == 0 and beat != rest_symbol:
            accented.append(accent_symbol)
        else:
            accented.append(beat)
    return accented


def overlay_patterns(a, b):
    """
    Overlay two measures (same length) and combine symbols.
    Example: 'X' over '-' stays 'X'; 'X' + 'o' becomes 'X+o'.
    """
    combined = []
    for i in range(len(a)):
        if a[i] == rest_symbol and b[i] == rest_symbol:
            combined.append(rest_symbol)
        elif a[i] == rest_symbol:
            combined.append(b[i])
        elif b[i] == rest_symbol:
            combined.append(a[i])
        else:
            combined.append(f"{a[i]}+{b[i]}")
    return combined


def render(measure, title="Measure"):
    """
    Print a labeled measure on one line.
    """
    print(f"{title}: {' '.join(measure)}")


def play_measure(measure, bpm_val=None):
    """
    Play a measure as simple beeps (Windows only).
    Symbol mapping:
    - hit_symbol (X): 440 Hz
    - accent_symbol (!): 660 Hz
    - 'o': 528 Hz (secondary voice)
    - rest_symbol (-): silence
    """
    beat_ms = int(1000 * (60.0 / (bpm_val or bpm)))
    for s in measure:
        if s == rest_symbol:
            time.sleep(beat_ms / 1000.0)
        elif s == accent_symbol:
            play_tone(660, beat_ms)
        elif s == hit_symbol:
            play_tone(440, beat_ms)
        elif s == 'o':
            play_tone(528, beat_ms)
        else:
            # composite symbols like "X+o": play quick split tones
            parts = s.split('+')
            part_ms = max(50, beat_ms // max(1, len(parts)))
            for p in parts:
                freq = 440 if p == hit_symbol else (660 if p == accent_symbol else (528 if p == 'o' else 392))
                play_tone(freq, part_ms)


# Song sections (students can rewrite)
def verse():
    base = make_measure(tempo)                 # alternating X - pattern
    accented = accent_every_n(base, accent_every)
    render(base, "Verse (base)")
    render(accented, f"Verse (accent x{accent_every})")
    play_measure(base)
    play_measure(accented)


def chorus():
    # user-defined pattern (students can edit this list)
    pattern_a = ["X", "X", rest_symbol, "X"]
    pattern_b = [rest_symbol, "o", rest_symbol, "o"]  # a second voice
    a = make_measure(tempo, pattern_a)
    b = make_measure(tempo, pattern_b)
    combined = overlay_patterns(a, b)
    render(a, "Chorus A")
    render(b, "Chorus B")
    render(combined, "Chorus (overlay)")
    play_measure(a)
    play_measure(b)
    play_measure(combined)


def main():
    print("=== Rhythm Workshop ===")
    print(f"tempo={tempo}, accent_every={accent_every}")
    verse()
    chorus()
    # TODO: Challenge 1 - change tempo to 12 or 16 and re-run
    # TODO: Challenge 2 - make a new function 'bridge()' with your own pattern
    # TODO: Challenge 3 - ask for user input (e.g., input() for tempo) and use it
    # TODO: Debate - claim which design is clearer: one long function OR small functions for verse/chorus; support with program output


if __name__ == "__main__":
    main()
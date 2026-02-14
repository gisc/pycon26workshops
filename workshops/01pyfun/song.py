"""
Catchy Song Generator (Windows)

Generates a short, catchy melody using a major pentatonic scale and plays it
with simple beeps on Windows via winsound.

Run: `python workshops/01pyfun/song.py --bpm 120 --key C`

Notes:
- If sound isn't available, the script prints the sequence only.
- Designed for quick, memorable hooks: repeat and vary a motif.
"""

import time
import math
import argparse
import sys
import os
import wave
import struct
import tempfile
import subprocess
import shutil

try:
    import winsound  # Windows-only
    _AUDIO_AVAILABLE = True
except Exception:
    winsound = None
    _AUDIO_AVAILABLE = False


# Defaults
DEFAULT_BPM = 120
DEFAULT_KEY = "C"  # C4 root
ENABLE_AUDIO = True


NOTE_TO_SEMITONES = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3,
    "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8,
    "A": 9, "A#": 10, "Bb": 10, "B": 11,
}


def midi_to_freq(midi: int) -> float:
    """Convert MIDI note number to frequency (Hz). A4=440 at MIDI 69."""
    return 440.0 * (2 ** ((midi - 69) / 12.0))


def key_root_midi(key: str) -> int:
    """Return the MIDI number for the key's root at C4=60 baseline."""
    key = key.strip()
    semitones = NOTE_TO_SEMITONES.get(key, 0)
    return 60 + semitones  # C4 as 60


def major_pentatonic(root_midi: int):
    """Return MIDI notes for major pentatonic degrees relative to root."""
    intervals = [0, 2, 4, 7, 9]  # 1,2,3,5,6 degrees
    return [root_midi + i for i in intervals]


def bpm_to_ms(bpm: int, beats: float) -> int:
    """Convert beat duration at given bpm to milliseconds."""
    return int((60_000 / bpm) * beats)


def clamp_freq(freq: float) -> int:
    """Clamp frequency to winsound range [37, 32767] and cast to int."""
    return max(37, min(32767, int(round(freq))))

def _synth_sine(freq_hz: float, dur_ms: int, volume: float = 0.3, sr: int = 44100) -> bytes:
    n_samples = max(1, int(sr * (dur_ms / 1000.0)))
    frames = bytearray()
    for i in range(n_samples):
        t = i / sr
        sample = int(volume * 32767 * math.sin(2 * math.pi * freq_hz * t))
        frames += struct.pack('<h', sample)
    return bytes(frames)

def _play_wave_bytes(frames: bytes, sr: int = 44100):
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
            cmd = shutil.which('aplay') or shutil.which('paplay')
            if cmd is not None:
                subprocess.run([cmd, tmp_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                duration_sec = len(frames) / (2 * sr)
                time.sleep(duration_sec)
        else:
            duration_sec = len(frames) / (2 * sr)
            time.sleep(duration_sec)
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


def play_note(freq_hz: float, dur_ms: int):
    if not ENABLE_AUDIO:
        return
    if sys.platform.startswith('win') and _AUDIO_AVAILABLE and winsound is not None:
        winsound.Beep(clamp_freq(freq_hz), max(20, int(dur_ms)))
    else:
        frames = _synth_sine(freq_hz, int(dur_ms))
        _play_wave_bytes(frames, SR)


def rest(dur_ms: int):
    time.sleep(dur_ms / 1000.0)


def build_hook(scale_freqs):
    """A simple 8-note hook: repeat with slight variation for catchiness."""
    # Pick degrees by index for strong consonance
    d1, d3, d5, d6 = scale_freqs[0], scale_freqs[2], scale_freqs[3], scale_freqs[4]
    motif = [d1, d3, d5, d3, d1, d6, d5, d3]
    rhythm = [0.5, 0.5, 1, 1, 0.5, 0.5, 1, 1]  # short-short-long-long pattern
    return motif, rhythm


def vary_motif(motif, semitone_shift=2):
    """Lift the motif slightly for a verse variation (transpose up)."""
    return [freq * (2 ** (semitone_shift / 12.0)) for freq in motif]


def play_sequence(freqs, beats, bpm):
    for f, b in zip(freqs, beats):
        dur = bpm_to_ms(bpm, b)
        play_note(f, dur)


def print_sequence(freqs, beats, title):
    labels = [f"{round(f)}Hz/{b}b" for f, b in zip(freqs, beats)]
    print(f"{title}: {' | '.join(labels)}")


def build_song(key: str, bpm: int):
    root = key_root_midi(key)
    scale = major_pentatonic(root)
    scale_freqs = [midi_to_freq(m) for m in scale]

    hook, hook_r = build_hook(scale_freqs)
    verse, verse_r = vary_motif(hook, 2), hook_r
    chorus, chorus_r = hook, hook_r  # reuse hook for chorus for memorability

    # Structure: intro (rest), hook x2, verse, chorus x2, outro (rest)
    sections = [
        ([], [1], "Intro (rest)"),
        (hook, hook_r, "Hook A"),
        (hook, hook_r, "Hook B"),
        (verse, verse_r, "Verse"),
        (chorus, chorus_r, "Chorus A"),
        (chorus, chorus_r, "Chorus B"),
        ([], [1], "Outro (rest)"),
    ]
    return sections


def main():
    parser = argparse.ArgumentParser(description="Generate a short, catchy song")
    parser.add_argument("--bpm", type=int, default=DEFAULT_BPM, help="Beats per minute")
    parser.add_argument("--key", type=str, default=DEFAULT_KEY, help="Musical key (e.g., C, D, E, F, G, A, B)")
    parser.add_argument("--mute", action="store_true", help="Disable audio playback")
    args = parser.parse_args()

    global ENABLE_AUDIO
    ENABLE_AUDIO = not args.mute

    def _audio_available():
        if sys.platform.startswith('win'):
            return _AUDIO_AVAILABLE and winsound is not None
        if sys.platform == 'darwin':
            return shutil.which('afplay') is not None
        if sys.platform.startswith('linux'):
            return shutil.which('aplay') is not None or shutil.which('paplay') is not None
        return False

    print(f"=== Catchy Song === key={args.key}, bpm={args.bpm}, audio={'on' if ENABLE_AUDIO and _audio_available() else 'off'}")
    sections = build_song(args.key, args.bpm)
    for freqs, beats, title in sections:
        print_sequence(freqs, beats, title)
        if not freqs:  # rest section
            rest(bpm_to_ms(args.bpm, beats[0]))
        else:
            play_sequence(freqs, beats, args.bpm)

    print("Done.")


if __name__ == "__main__":
    main()
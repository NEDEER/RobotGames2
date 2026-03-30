"""
robot_voice.py
--------------
Cute, friendly robot voice for children's games.
Simple approach: higher pitch + faster rate = warm cartoon character voice.
NO scary metallic effects, NO vibrato, NO ring modulation.

Requirements (install once):
    pip install numpy scipy pygame pyttsx3

Usage in any game — replace the speak() block with:
    from robot_voice import speak
"""

import os
import threading
import tempfile
import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
import pygame
import pyttsx3

# -------------------------
# WINDOWS COM INIT (pyttsx3 in threads)
# -------------------------

def _maybe_init_com_for_thread():
    """
    On Windows, pyttsx3 uses SAPI (COM). When called from a background thread,
    COM must be initialized for that thread or you'll get:
      [WinError -2147221008] CoInitialize has not been called
    """
    if not sys.platform.startswith("win"):
        return None
    try:
        import ctypes
        hr = ctypes.windll.ole32.CoInitializeEx(None, 2)  # COINIT_APARTMENTTHREADED
        # RPC_E_CHANGED_MODE (0x80010106) means COM already initialized differently; proceed.
        if hr not in (0, 0x80010106):
            return None
        return ctypes.windll.ole32.CoUninitialize
    except Exception:
        return None

# -------------------------
# INIT PYGAME MIXER
# -------------------------
pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)

# -------------------------
# SETTINGS  (easy to tune)
# -------------------------

# Pitch: 1.0 = normal, 1.3 = friendly cute, 1.5 = chipmunk
# For a warm child-friendly robot: 1.25 - 1.35
PITCH_FACTOR = 1.3

# Speed of speaking
TTS_RATE = 120

# -------------------------
# PITCH SHIFT (clean, no artifacts)
# -------------------------

def _pitch_shift(samples, sr, factor):
    """Raise pitch by resampling — clean, no metallic sound."""
    if abs(factor - 1.0) < 0.01:
        return samples
    num = int(round(factor * 1000))
    den = 1000
    g = gcd(num, den)
    num //= g
    den //= g
    num = min(num, 200)
    den = min(den, 200)
    return resample_poly(samples.astype(np.float32), den, num)

# -------------------------
# ENGLISH VOICE SELECTION
# -------------------------

def _find_english_voice(voices):
    """
    Find the best English voice on Windows.
    Priority order:
      1. Known Windows English voices by name (Zira, David, Mark, Hazel ...)
      2. Any voice whose language tag starts with 'en'
      3. Any voice whose id/name string contains 'english' or 'en-'
      4. Fallback: whatever is first in the list
    """
    ENGLISH_NAMES = ["Zira", "David", "Mark", "Hazel", "Susan", "George", "Catherine", "James"]

    for v in voices:
        if any(name.lower() in v.name.lower() for name in ENGLISH_NAMES):
            print(f"[ROBOT VOICE] Voice selected: {v.name}")
            return v

    for v in voices:
        langs = getattr(v, "languages", [])
        if langs and str(langs[0]).lower().startswith("en"):
            print(f"[ROBOT VOICE] Voice selected: {v.name}")
            return v

    for v in voices:
        vid = (v.id + v.name).lower()
        if "english" in vid or "en-" in vid or "en_" in vid:
            print(f"[ROBOT VOICE] Voice selected: {v.name}")
            return v

    print(f"[ROBOT VOICE] No English voice found, using: {voices[0].name}")
    return voices[0]

# -------------------------
# SAVE TTS TO WAV
# -------------------------

def _tts_to_wav(text, path):
    com_uninit = _maybe_init_com_for_thread()
    engine = pyttsx3.init()
    engine.setProperty("rate", TTS_RATE)
    voices = engine.getProperty("voices")
    if voices:
        chosen = _find_english_voice(voices)
        engine.setProperty("voice", chosen.id)
    engine.save_to_file(text, path)
    engine.runAndWait()
    engine.stop()
    if com_uninit is not None:
        try:
            com_uninit()
        except Exception:
            pass

# -------------------------
# PROCESS WAV
# -------------------------

def _process_wav(input_path, output_path):
    try:
        sr, data = wavfile.read(input_path)
    except Exception as e:
        print(f"[ROBOT VOICE] Could not read wav: {e}")
        return False

    if data.ndim == 2:
        data = data.mean(axis=1)

    if data.dtype == np.int16:
        samples = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        samples = data.astype(np.float32) / 2147483648.0
    else:
        samples = data.astype(np.float32)

    # Only pitch shift — nothing scary
    samples = _pitch_shift(samples, sr, PITCH_FACTOR)

    peak = np.max(np.abs(samples))
    if peak > 0:
        samples = samples / peak * 0.92

    output = (samples * 32767).astype(np.int16)
    wavfile.write(output_path, sr, output)
    return True

# -------------------------
# TTS THREAD CONTROL
# -------------------------

_tts_lock = threading.Lock()
_current_tts_thread = None

# -------------------------
# PUBLIC: speak()
# -------------------------

def speak(text):
    """Speak with a cute, friendly, child-safe robot voice."""
    global _current_tts_thread

    def _run():
        with _tts_lock:
            raw_wav = tempfile.mktemp(suffix="_raw.wav")
            fx_wav  = tempfile.mktemp(suffix="_fx.wav")
            try:
                print("Robot:", text)
                _tts_to_wav(text, raw_wav)

                if not os.path.exists(raw_wav) or os.path.getsize(raw_wav) == 0:
                    print("[ROBOT VOICE] TTS produced no audio")
                    return

                ok = _process_wav(raw_wav, fx_wav)
                target = fx_wav if (ok and os.path.exists(fx_wav)) else raw_wav
                pygame.mixer.music.load(target)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(50)

            except Exception as e:
                print(f"[ROBOT VOICE ERROR] {e}")
            finally:
                for f in [raw_wav, fx_wav]:
                    try:
                        if os.path.exists(f): os.remove(f)
                    except Exception:
                        pass

    if _current_tts_thread is None or not _current_tts_thread.is_alive():
        _current_tts_thread = threading.Thread(target=_run, daemon=True)
        _current_tts_thread.start()
    else:
        def _wait_and_run():
            _current_tts_thread.join()
            _run()
        t = threading.Thread(target=_wait_and_run, daemon=True)
        t.start()


# -------------------------
# TEST
# -------------------------
if __name__ == "__main__":
    import time
    print("Testing cute robot voice...")
    speak("Hello! I am your robot friend!")
    time.sleep(4)
    speak("Can you find the apple? Amazing! You are so smart!")
    time.sleep(6)
    print("Done.")
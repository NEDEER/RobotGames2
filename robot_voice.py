import os
import threading
import tempfile
import sys
from math import gcd

import numpy as np
import pygame
import pyttsx3
from scipy.io import wavfile
from scipy.signal import resample_poly


def _maybe_init_com_for_thread():
    if not sys.platform.startswith("win"):
        return None
    try:
        import ctypes

        hr = ctypes.windll.ole32.CoInitializeEx(None, 2)
        if hr not in (0, 0x80010106):
            return None
        return ctypes.windll.ole32.CoUninitialize
    except Exception:
        return None


def _ensure_mixer():
    if not pygame.mixer.get_init():
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)


PITCH_FACTOR = 1.3
TTS_RATE = 120
_tts_lock = threading.Lock()
_current_tts_thread = None


def _pitch_shift(samples, factor):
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


def _find_english_voice(voices):
    english_names = ["Zira", "David", "Mark", "Hazel", "Susan", "George", "Catherine", "James"]

    for v in voices:
        if any(name.lower() in v.name.lower() for name in english_names):
            return v

    for v in voices:
        langs = getattr(v, "languages", [])
        if langs and str(langs[0]).lower().startswith("en"):
            return v

    for v in voices:
        vid = (v.id + v.name).lower()
        if "english" in vid or "en-" in vid or "en_" in vid:
            return v

    return voices[0] if voices else None


def _tts_to_wav(text, path):
    com_uninit = _maybe_init_com_for_thread()
    engine = pyttsx3.init()
    engine.setProperty("rate", TTS_RATE)
    voices = engine.getProperty("voices")
    chosen = _find_english_voice(voices)
    if chosen is not None:
        engine.setProperty("voice", chosen.id)
    engine.save_to_file(text, path)
    engine.runAndWait()
    engine.stop()
    if com_uninit is not None:
        try:
            com_uninit()
        except Exception:
            pass


def _process_wav(input_path, output_path):
    sr, data = wavfile.read(input_path)
    if data.ndim == 2:
        data = data.mean(axis=1)
    if data.dtype == np.int16:
        samples = data.astype(np.float32) / 32768.0
    elif data.dtype == np.int32:
        samples = data.astype(np.float32) / 2147483648.0
    else:
        samples = data.astype(np.float32)

    samples = _pitch_shift(samples, PITCH_FACTOR)
    peak = np.max(np.abs(samples))
    if peak > 0:
        samples = samples / peak * 0.92
    output = (samples * 32767).astype(np.int16)
    wavfile.write(output_path, sr, output)


def speak(text):
    global _current_tts_thread

    def _run():
        with _tts_lock:
            _ensure_mixer()
            raw_wav = tempfile.mktemp(suffix="_raw.wav")
            fx_wav = tempfile.mktemp(suffix="_fx.wav")
            try:
                _tts_to_wav(text, raw_wav)
                target = raw_wav
                if os.path.exists(raw_wav) and os.path.getsize(raw_wav) > 0:
                    _process_wav(raw_wav, fx_wav)
                    if os.path.exists(fx_wav):
                        target = fx_wav
                voice_sound = pygame.mixer.Sound(target)
                channel = pygame.mixer.Channel(1)
                channel.play(voice_sound)
                while channel.get_busy():
                    pygame.time.wait(50)
            except Exception as e:
                print(f"[ROBOT VOICE ERROR] {e}")
            finally:
                for f in (raw_wav, fx_wav):
                    try:
                        if os.path.exists(f):
                            os.remove(f)
                    except Exception:
                        pass

    if _current_tts_thread is None or not _current_tts_thread.is_alive():
        _current_tts_thread = threading.Thread(target=_run, daemon=True)
        _current_tts_thread.start()
    else:
        def _wait_and_run():
            _current_tts_thread.join()
            _run()
        threading.Thread(target=_wait_and_run, daemon=True).start()

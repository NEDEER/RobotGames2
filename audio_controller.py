import pygame
import tkinter as tk
from tkinter import ttk
import os
import hashlib
import shutil
import subprocess
import json
import threading
import time
import copy

# =========================================================
# PATH HELPERS (robust filenames + odd extensions like .mp4a)
# =========================================================
def _repo_root_dir():
    # This file lives in the RobotGames project root in this repo layout.
    return os.path.dirname(os.path.abspath(__file__))


def _strip_at_prefix(name: str) -> str:
    # Windows / downloads sometimes prefix files with "@"
    return name[1:] if name.startswith("@") else name


def _sha1_short(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", errors="ignore")).hexdigest()[:12]


def _find_existing_path(candidates):
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return None


def resolve_existing_file(base_dir: str, filename: str):
    """
    Return an existing path for `filename` in `base_dir`, tolerating a leading '@'
    and a few common extension variants.
    """
    if not filename:
        return None

    name = _strip_at_prefix(filename)
    stem, ext = os.path.splitext(name)

    candidates = []
    # Exact + @-prefixed
    candidates.append(os.path.join(base_dir, name))
    candidates.append(os.path.join(base_dir, "@" + name))

    # Common alternate extensions people end up with after exporting/converting
    if ext.lower() in (".mp4a", ".m4a", ".mp4"):
        for alt in (".m4a", ".mp4", ".aac", ".mp3", ".ogg", ".wav"):
            candidates.append(os.path.join(base_dir, stem + alt))
            candidates.append(os.path.join(base_dir, "@" + stem + alt))

    return _find_existing_path(candidates)


_CACHE_DIR = os.path.join(_repo_root_dir(), ".audio_cache")
os.makedirs(_CACHE_DIR, exist_ok=True)


def _which(cmd: str):
    return shutil.which(cmd)


def ensure_pygame_loadable_sound_path(file_path: str):
    """
    pygame.mixer.Sound can be picky about containers/codecs. If loading fails, try
    converting to WAV via ffmpeg (if installed) into a persistent cache file.
    """
    if not file_path or not os.path.exists(file_path):
        return file_path

    try:
        pygame.mixer.Sound(file_path)
        return file_path
    except Exception:
        pass

    ffmpeg = _which("ffmpeg")
    if not ffmpeg:
        print(
            "[WARNING] Cannot decode ambient audio with pygame; install ffmpeg OR convert "
            f"this file to .ogg/.wav: {file_path}"
        )
        return file_path

    cache_name = f"{_sha1_short(os.path.abspath(file_path))}.wav"
    out_path = os.path.join(_CACHE_DIR, cache_name)
    if os.path.exists(out_path) and os.path.getsize(out_path) > 0:
        return out_path

    try:
        # -y overwrite, -vn no video
        subprocess.run(
            [ffmpeg, "-y", "-i", file_path, "-vn", "-ac", "2", "-ar", "44100", out_path],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return out_path
    except Exception as e:
        print(f"[WARNING] ffmpeg conversion failed for {file_path}: {e}")
        return file_path


def resolve_main_music_path():
    root = _repo_root_dir()
    return resolve_existing_file(
        root,
        "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
    )


# =========================================================
# SHARED MUSIC STATE (main launcher + all games, separate processes)
# =========================================================
def _music_state_path():
    return os.path.join(_repo_root_dir(), "music_state.json")


_DEFAULT_MUSIC_STATE = {
    "main_volume": 0.4,
    "main_on": True,
    "ambient_master": 0.5,
    "ambient": {"rain": False, "ocean": False, "forest": False},
}

_music_state_lock = threading.Lock()
_last_applied_raw = ""
_last_written_raw = ""
_applying_shared_state = False
_sync_ui = {}  # filled by create_music_controls


def _normalize_music_state(data):
    if not isinstance(data, dict):
        return copy.deepcopy(_DEFAULT_MUSIC_STATE)
    out = copy.deepcopy(_DEFAULT_MUSIC_STATE)
    if "main_volume" in data:
        out["main_volume"] = max(0.0, min(1.0, float(data["main_volume"])))
    if "main_on" in data:
        out["main_on"] = bool(data["main_on"])
    if "ambient_master" in data:
        out["ambient_master"] = max(0.0, min(1.0, float(data["ambient_master"])))
    amb = data.get("ambient")
    if isinstance(amb, dict):
        for k in ("rain", "ocean", "forest"):
            if k in amb:
                out["ambient"][k] = bool(amb[k])
    return out


def read_music_state():
    """Load shared music settings from disk (used by all apps)."""
    path = _music_state_path()
    with _music_state_lock:
        if not os.path.exists(path):
            return copy.deepcopy(_DEFAULT_MUSIC_STATE)
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            return copy.deepcopy(_DEFAULT_MUSIC_STATE)
    # Legacy: {"paused": bool, "volume": float}
    if "ambient" not in data and ("volume" in data or "paused" in data):
        data = {
            "main_volume": float(data.get("volume", _DEFAULT_MUSIC_STATE["main_volume"])),
            "main_on": not bool(data.get("paused", False)),
            "ambient_master": _DEFAULT_MUSIC_STATE["ambient_master"],
            "ambient": copy.deepcopy(_DEFAULT_MUSIC_STATE["ambient"]),
        }
    return _normalize_music_state(data)


def _atomic_write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def write_music_state(state_dict):
    """Persist settings so other processes (launcher / games) can read them."""
    global _last_written_raw, _last_applied_raw
    normalized = _normalize_music_state(state_dict)
    path = _music_state_path()
    with _music_state_lock:
        _atomic_write_json(path, normalized)
        with open(path, "r", encoding="utf-8") as f:
            disk_raw = f.read()
        _last_written_raw = disk_raw
        _last_applied_raw = disk_raw


def _persist_from_ui():
    """Save current UI + mixer snapshot (skip while applying external file)."""
    global _applying_shared_state
    if _applying_shared_state:
        return
    if not _sync_ui:
        write_music_state(_snapshot_from_mixer())
        return
    ui = _sync_ui
    st = {
        "main_volume": float(ui["music_slider"].get()) / 100.0,
        "main_on": bool(ui["main_on"].get()),
        "ambient_master": ui["ambient_master"]["v"],
        "ambient": {
            "rain": bool(ui["rain_var"].get()),
            "ocean": bool(ui["ocean_var"].get()),
            "forest": bool(ui["forest_var"].get()),
        },
    }
    write_music_state(_normalize_music_state(st))


def _snapshot_from_mixer():
    global _applying_shared_state
    if _applying_shared_state:
        return copy.deepcopy(_DEFAULT_MUSIC_STATE)
    st = {
        "main_volume": float(mixer.volumes.get("main", 0.4)),
        "main_on": True,
        "ambient_master": 0.5,
        "ambient": {
            "rain": bool(mixer.is_playing["rain"]),
            "ocean": bool(mixer.is_playing["ocean"]),
            "forest": bool(mixer.is_playing["forest"]),
        },
    }
    for k in ("rain", "ocean", "forest"):
        if mixer.is_playing[k]:
            st["ambient_master"] = float(mixer.volumes.get(k, 0.5))
            break
    return _normalize_music_state(st)


def apply_mixer_from_state(state):
    """
    Apply saved state to pygame mixer (no Tk). Safe to call from any thread.
    """
    if not isinstance(state, dict):
        return
    s = _normalize_music_state(state)
    am = s["ambient_master"]
    mv = s["main_volume"]

    mixer.set_volume("main", mv)
    if s["main_on"]:
        mixer.unpause_main()
    else:
        mixer.pause_main()

    for key in ("rain", "ocean", "forest"):
        want = s["ambient"][key]
        path = AMBIENT_FILES.get(key)
        if want and path and os.path.exists(path):
            if not mixer.is_playing[key]:
                mixer.play_ambient(key, path, volume=am)
            else:
                mixer.set_volume(key, am)
        else:
            if mixer.is_playing[key]:
                mixer.stop_ambient(key)


def _load_state_into_ui(state):
    """Update registered Tk widgets from state (main thread only)."""
    global _applying_shared_state
    if not _sync_ui:
        return
    ui = _sync_ui
    s = _normalize_music_state(state)
    _applying_shared_state = True
    try:
        ui["main_on"].set(s["main_on"])
        ui["music_slider"].set(s["main_volume"] * 100.0)
        ui["ambient_master"]["v"] = s["ambient_master"]
        ui["ambient_slider"].set(s["ambient_master"] * 100.0)
        ui["volume_label"].config(text=f"{int(s['ambient_master'] * 100)}%")
        ui["rain_var"].set(s["ambient"]["rain"])
        ui["ocean_var"].set(s["ambient"]["ocean"])
        ui["forest_var"].set(s["ambient"]["forest"])
    finally:
        _applying_shared_state = False


def _music_state_poller():
    global _last_applied_raw
    path = _music_state_path()
    while True:
        time.sleep(0.2)
        try:
            with _music_state_lock:
                if not os.path.exists(path):
                    continue
                with open(path, "r", encoding="utf-8") as f:
                    raw = f.read()
            if not raw.strip() or raw == _last_applied_raw:
                continue
            state = _normalize_music_state(json.loads(raw))
            _last_applied_raw = raw
            top = _sync_ui.get("toplevel")

            def apply_external(st=state):
                apply_mixer_from_state(st)
                _load_state_into_ui(st)

            if top is not None:
                try:
                    if top.winfo_exists():
                        top.after(0, lambda: apply_external(state))
                        continue
                except Exception:
                    pass
            apply_external(state)
        except Exception:
            pass


def _start_music_state_poller():
    t = threading.Thread(target=_music_state_poller, daemon=True)
    t.start()


# =========================================================
# AUDIO MIXER MANAGER
# =========================================================
class AudioMixer:
    """Manages main music + 3 ambient sound channels with mixing."""
    
    def __init__(self):
        # Reserve enough mixer channels for music + ambient + other app sounds.
        # Note: `robot_voice.py` uses pygame Channel 1 for TTS, so keep ambient off 1.
        if pygame.mixer.get_init() is None:
            pygame.mixer.pre_init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.init()
        pygame.mixer.set_num_channels(16)
        
        self.ambient_sounds = {
            "rain": None,
            "ocean": None,
            "forest": None,
        }
        
        self.volumes = {
            "main": 0.4,
            "rain": 0.5,
            "ocean": 0.5,
            "forest": 0.5,
        }
        
        self.is_playing = {
            "rain": False,
            "ocean": False,
            "forest": False,
        }
        
        self.channels = {
            "rain": pygame.mixer.Channel(0),
            "ocean": pygame.mixer.Channel(2),
            "forest": pygame.mixer.Channel(3),
        }
    
    def play_music(self, file_path, volume=0.4):
        """Play main background music (loops forever)."""
        try:
            if not os.path.exists(file_path):
                print(f"[WARNING] Music file not found: {file_path}")
                return
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.set_volume(volume)
            pygame.mixer.music.play(-1)  # Loop forever
            self.volumes["main"] = volume
        except Exception as e:
            print(f"[ERROR] Failed to play music: {e}")
    
    def play_ambient(self, sound_type, file_path, volume=None):
        """Play ambient sound (rain/ocean/forest) with looping."""
        try:
            if not file_path or not os.path.exists(file_path):
                print(f"[WARNING] Ambient file not found: {file_path}")
                return

            # Use stored volume if not provided
            if volume is None:
                volume = self.volumes[sound_type]

            load_path = ensure_pygame_loadable_sound_path(file_path)
            sound = pygame.mixer.Sound(load_path)
            
            # Set volume on the sound object
            sound.set_volume(volume)
            
            channel = self.channels[sound_type]
            # Set volume on the channel too
            channel.set_volume(volume)
            channel.play(sound, loops=-1)  # Loop forever
            
            self.ambient_sounds[sound_type] = sound
            self.volumes[sound_type] = volume
            self.is_playing[sound_type] = True
            
            print(f"[INFO] Playing {sound_type} at volume {volume} from {file_path}")
        except Exception as e:
            print(f"[ERROR] Failed to play {sound_type}: {e}")
            import traceback
            traceback.print_exc()
    
    def stop_ambient(self, sound_type):
        """Stop an ambient sound."""
        try:
            self.channels[sound_type].stop()
            self.is_playing[sound_type] = False
            print(f"[INFO] Stopped {sound_type}")
        except Exception as e:
            print(f"[ERROR] Failed to stop {sound_type}: {e}")
    
    def set_volume(self, sound_type, volume):
        """Set volume (0.0 to 1.0) for any sound."""
        volume = max(0.0, min(1.0, volume))
        self.volumes[sound_type] = volume
        
        if sound_type == "main":
            pygame.mixer.music.set_volume(volume)
        else:
            # Update the sound object volume
            if self.ambient_sounds[sound_type]:
                self.ambient_sounds[sound_type].set_volume(volume)
            # Also update channel volume for currently playing sound
            if self.is_playing[sound_type]:
                self.channels[sound_type].set_volume(volume)

    def pause_main(self):
        try:
            pygame.mixer.music.pause()
        except Exception:
            pass

    def unpause_main(self):
        try:
            pygame.mixer.music.unpause()
        except Exception:
            pass
    
    def stop_all(self):
        """Stop all audio."""
        pygame.mixer.music.stop()
        for sound_type in ["rain", "ocean", "forest"]:
            self.stop_ambient(sound_type)


# Global mixer instance
mixer = AudioMixer()

# File paths (set by main.py)
AMBIENT_FILES = {
    "rain": None,
    "ocean": None,
    "forest": None,
}


# =========================================================
# MUSIC CONTROL WIDGET — full-width safe layout (two rows, pack)
# =========================================================
def create_music_controls(parent, bg="#0F172A", fg="white"):
    """
    Two-row layout so nothing is clipped when the header is narrow.
    Row 1: Piano on/off + main volume.
    Row 2: Ambient select/deselect + All/None + ambient master volume.
    Checkbutton indicatoron=0 reads as a clear on/off pill on Windows.
    """
    panel = "#1E293B"
    off_bg = "#334155"
    on_select = "#059669"
    accent = "#A78BFA"

    control_frame = tk.Frame(parent, bg=bg)
    card = tk.Frame(
        control_frame,
        bg=panel,
        highlightbackground="#64748B",
        highlightthickness=2,
        padx=12,
        pady=8,
    )
    card.pack(fill="x")

    tk.Label(
        card,
        text="🔊  Sound",
        font=("Comic Sans MS", 12, "bold"),
        bg=panel,
        fg=accent,
    ).pack(anchor="w")

    ambient_master = {"v": 0.5}

    # ----- Row 1: piano -----
    row1 = tk.Frame(card, bg=panel)
    row1.pack(fill="x", pady=(6, 0))

    tk.Label(row1, text="Piano", font=("Comic Sans MS", 9), bg=panel, fg="#94A3B8").pack(
        side="left", padx=(0, 6)
    )

    main_on = tk.BooleanVar(value=True)

    def sync_main_audio():
        if main_on.get():
            mixer.unpause_main()
        else:
            mixer.pause_main()
        _persist_from_ui()

    tk.Checkbutton(
        row1,
        text=" On ",
        variable=main_on,
        command=sync_main_audio,
        indicatoron=0,
        font=("Comic Sans MS", 10, "bold"),
        bg=off_bg,
        fg="#F1F5F9",
        selectcolor=on_select,
        activebackground=off_bg,
        activeforeground="#FFFFFF",
        relief="raised",
        bd=2,
        padx=10,
        pady=4,
        cursor="hand2",
        highlightthickness=0,
    ).pack(side="left", padx=(0, 10))

    tk.Label(row1, text="Vol", font=("Comic Sans MS", 9), bg=panel, fg="#94A3B8").pack(
        side="left", padx=(0, 4)
    )
    def on_main_volume(v):
        mixer.set_volume("main", float(v) / 100)
        _persist_from_ui()

    music_slider = ttk.Scale(
        row1,
        from_=0,
        to=100,
        orient="horizontal",
        length=120,
        command=on_main_volume,
    )
    music_slider.set(mixer.volumes["main"] * 100)
    music_slider.pack(side="left")

    # ----- Row 2: ambient -----
    row2 = tk.Frame(card, bg=panel)
    row2.pack(fill="x", pady=(8, 0))

    tk.Label(row2, text="Ambient", font=("Comic Sans MS", 9), bg=panel, fg="#94A3B8").pack(
        side="left", padx=(0, 8)
    )

    rain_var = tk.BooleanVar(value=False)
    ocean_var = tk.BooleanVar(value=False)
    forest_var = tk.BooleanVar(value=False)

    def _ambient_apply(sound_type, file_key):
        var = {"rain": rain_var, "ocean": ocean_var, "forest": forest_var}[sound_type]
        if var.get():
            if AMBIENT_FILES.get(file_key):
                mixer.play_ambient(
                    sound_type,
                    AMBIENT_FILES[file_key],
                    volume=ambient_master["v"],
                )
            else:
                var.set(False)
                print(f"[WARNING] No audio file for {sound_type}")
        else:
            if mixer.is_playing[sound_type]:
                mixer.stop_ambient(sound_type)
        _persist_from_ui()

    chk_kw = dict(
        indicatoron=0,
        font=("Comic Sans MS", 9, "bold"),
        bg=off_bg,
        fg="#F1F5F9",
        selectcolor=on_select,
        activebackground=off_bg,
        activeforeground="#FFFFFF",
        relief="raised",
        bd=2,
        padx=6,
        pady=4,
        cursor="hand2",
        highlightthickness=0,
    )

    tk.Checkbutton(
        row2,
        text=" 🌧 ",
        variable=rain_var,
        command=lambda: _ambient_apply("rain", "rain"),
        **chk_kw,
    ).pack(side="left", padx=2)
    tk.Checkbutton(
        row2,
        text=" 🌊 ",
        variable=ocean_var,
        command=lambda: _ambient_apply("ocean", "ocean"),
        **chk_kw,
    ).pack(side="left", padx=2)
    tk.Checkbutton(
        row2,
        text=" 🔥 ",
        variable=forest_var,
        command=lambda: _ambient_apply("forest", "forest"),
        **chk_kw,
    ).pack(side="left", padx=2)

    def ambient_all_on():
        for st, fk, var in (
            ("rain", "rain", rain_var),
            ("ocean", "ocean", ocean_var),
            ("forest", "forest", forest_var),
        ):
            if not AMBIENT_FILES.get(fk):
                continue
            var.set(True)
            if not mixer.is_playing[st]:
                mixer.play_ambient(st, AMBIENT_FILES[fk], volume=ambient_master["v"])
        _persist_from_ui()

    def ambient_all_off():
        for st, var in (("rain", rain_var), ("ocean", ocean_var), ("forest", forest_var)):
            var.set(False)
            if mixer.is_playing[st]:
                mixer.stop_ambient(st)
        _persist_from_ui()

    tk.Button(
        row2,
        text="All",
        font=("Comic Sans MS", 9, "bold"),
        bg="#6366F1",
        fg="white",
        relief="flat",
        padx=10,
        pady=4,
        cursor="hand2",
        command=ambient_all_on,
    ).pack(side="left", padx=(10, 2))

    tk.Button(
        row2,
        text="None",
        font=("Comic Sans MS", 9, "bold"),
        bg="#64748B",
        fg="white",
        relief="flat",
        padx=10,
        pady=4,
        cursor="hand2",
        command=ambient_all_off,
    ).pack(side="left", padx=2)

    vol_box = tk.Frame(row2, bg=panel)
    vol_box.pack(side="left", padx=(12, 0))

    volume_label = tk.Label(
        vol_box,
        text="50%",
        font=("Comic Sans MS", 9, "bold"),
        bg=panel,
        fg="#FCD34D",
        width=4,
    )
    volume_label.pack(side="left", padx=(0, 6))

    def update_ambient_volume(vol):
        v = float(vol) / 100
        ambient_master["v"] = v
        volume_label.config(text=f"{int(v * 100)}%")
        for sound_type in ("rain", "ocean", "forest"):
            mixer.set_volume(sound_type, v)
        _persist_from_ui()

    tk.Label(vol_box, text="Amb", font=("Comic Sans MS", 8), bg=panel, fg="#94A3B8").pack(
        side="left", padx=(0, 4)
    )
    ambient_slider = ttk.Scale(
        vol_box,
        from_=0,
        to=100,
        orient="horizontal",
        length=100,
        command=update_ambient_volume,
    )
    ambient_slider.set(50)
    ambient_slider.pack(side="left")

    # Register for cross-process sync + load last saved UI
    top = parent.winfo_toplevel()
    _sync_ui.clear()
    _sync_ui.update(
        {
            "toplevel": top,
            "main_on": main_on,
            "rain_var": rain_var,
            "ocean_var": ocean_var,
            "forest_var": forest_var,
            "music_slider": music_slider,
            "ambient_slider": ambient_slider,
            "ambient_master": ambient_master,
            "volume_label": volume_label,
        }
    )
    _load_state_into_ui(read_music_state())

    return control_frame


# =========================================================
# PUBLIC API
# =========================================================
def set_ambient_files(rain_path, ocean_path, forest_path):
    """Set the file paths for ambient sounds (call from main.py)."""
    AMBIENT_FILES["rain"] = rain_path
    AMBIENT_FILES["ocean"] = ocean_path
    AMBIENT_FILES["forest"] = forest_path
    print(f"[INFO] Ambient files set:")
    print(f"  Rain: {rain_path} - {'EXISTS' if rain_path and os.path.exists(rain_path) else 'NOT FOUND'}")
    print(f"  Ocean: {ocean_path} - {'EXISTS' if ocean_path and os.path.exists(ocean_path) else 'NOT FOUND'}")
    print(f"  Forest: {forest_path} - {'EXISTS' if forest_path and os.path.exists(forest_path) else 'NOT FOUND'}")
    
    # Test pygame mixer
    print(f"[INFO] Pygame mixer initialized: {pygame.mixer.get_init() is not None}")
    print(f"[INFO] Number of channels: {pygame.mixer.get_num_channels()}")


def diagnose_audio():
    """Print diagnostic information about audio system."""
    print("\n" + "="*50)
    print("AUDIO DIAGNOSTICS")
    print("="*50)
    print(f"Pygame mixer init: {pygame.mixer.get_init()}")
    print(f"Number of channels: {pygame.mixer.get_num_channels()}")
    print(f"\nMain music volume: {mixer.volumes['main']}")
    print(f"Main music playing: {pygame.mixer.music.get_busy()}")
    print(f"\nAmbient sounds:")
    for sound_type in ["rain", "ocean", "forest"]:
        print(f"  {sound_type}:")
        print(f"    File: {AMBIENT_FILES.get(sound_type, 'None')}")
        print(f"    Playing: {mixer.is_playing[sound_type]}")
        print(f"    Volume: {mixer.volumes[sound_type]}")
        print(f"    Channel busy: {mixer.channels[sound_type].get_busy()}")
    print("="*50 + "\n")


def init_default_ambient_assets():
    """
    Wire default ambient files for all games. `main.py` can still override via set_ambient_files().
    """
    root = _repo_root_dir()
    rain = resolve_existing_file(root, "rain.mp4a")
    ocean = resolve_existing_file(root, "ocean-waves.mp4a")
    fire = resolve_existing_file(root, "fire.mp4a")
    set_ambient_files(rain, ocean, fire)


# Default wiring so every game gets working ambient toggles without extra boilerplate.
init_default_ambient_assets()


def _bootstrap_shared_music_state():
    """Align poller cursor with on-disk file; create defaults if missing."""
    global _last_applied_raw
    path = _music_state_path()
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()
            data = json.loads(raw)
            # One-time migrate legacy {"volume","paused"} → full schema on disk
            if "ambient" not in data and ("volume" in data or "paused" in data):
                write_music_state(read_music_state())
            else:
                _last_applied_raw = raw
        except Exception:
            _last_applied_raw = ""
    else:
        write_music_state(copy.deepcopy(_DEFAULT_MUSIC_STATE))


_bootstrap_shared_music_state()
_start_music_state_poller()


def start_background_music(music_path, volume=0.4):
    """Start main background music and apply shared state (same as launcher / other games)."""
    state = read_music_state()
    v = float(state.get("main_volume", volume))
    mixer.play_music(music_path, volume=v)
    apply_mixer_from_state(state)


def stop_background_music():
    """Stop all audio."""
    mixer.stop_all()


def toggle_ambient_sound(sound_type):
    """Toggle an ambient sound on/off."""
    if mixer.is_playing[sound_type]:
        mixer.stop_ambient(sound_type)
    else:
        file_key = sound_type
        if AMBIENT_FILES[file_key]:
            mixer.play_ambient(sound_type, AMBIENT_FILES[file_key])


def is_ambient_playing(sound_type):
    """Check if an ambient sound is currently playing."""
    return mixer.is_playing[sound_type]


def speak(text):
    """Placeholder for text-to-speech (from robot_voice module)."""
    pass


# Export diagnose function for debugging
__all__ = [
    'create_music_controls',
    'start_background_music',
    'set_ambient_files',
    'stop_background_music',
    'resolve_existing_file',
    'resolve_main_music_path',
    'toggle_ambient_sound',
    'is_ambient_playing',
    'diagnose_audio',
]
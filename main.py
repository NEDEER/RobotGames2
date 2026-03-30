import tkinter as tk
import subprocess
import sys
import os
from audio_controller import (
    create_music_controls,
    start_background_music,
    set_ambient_files,
    stop_background_music,
    resolve_existing_file,
    resolve_main_music_path,
    toggle_ambient_sound,
    is_ambient_playing,
    diagnose_audio,
)
from robot_voice import speak

# =========================================================
# LANGUAGE
# =========================================================
LANG = "en"

TEXT = {
    "en": {
        "header":   "Robot Learning Games",
        "subtitle": "Choose a game to play ✨",
        "footer":   "Music plays across all games  •  Press Esc to exit",
        "play":     "PLAY",
        "exit":     "Exit",
        "dark":     "Dark",
        "light":    "Light",
        "lang_btn": "Arabic",
        "games": [
            {"title":"Color Game",       "desc":"Find the right color!"},
            {"title":"Animals Game",     "desc":"Guess the animal sound!"},
            {"title":"Emotion Game",     "desc":"Name that emotion!"},
            {"title":"Fruits & Veggies", "desc":"Identify fruits & vegetables!"},
            {"title":"Matching Game",    "desc":"Find the matching pairs!"},
            {"title":"Drawing Game",     "desc":"Draw shapes & objects!"},
        ]
    },
    "ar": {
        "header":   "العاب الروبوت التعليمية",
        "subtitle": "اختر لعبة للعب ✨",
        "footer":   "الموسيقى تعمل في جميع الالعاب  •  اضغط Esc للخروج",
        "play":     "العب",
        "exit":     "خروج",
        "dark":     "داكن",
        "light":    "فاتح",
        "lang_btn": "English",
        "games": [
            {"title":"لعبة الالوان",       "desc":"ابحث عن اللون الصحيح"},
            {"title":"لعبة الحيوانات",     "desc":"خمن صوت الحيوان"},
            {"title":"لعبة المشاعر",       "desc":"سمي هذا الشعور"},
            {"title":"الفواكه والخضروات",  "desc":"تعرف على الفواكه والخضروات"},
            {"title":"لعبة المطابقة",      "desc":"ابحث عن الازواج المتطابقة"},
            {"title":"لعبة الرسم",         "desc":"ارسم الاشكال والاشياء"},
        ]
    }
}

def T(key):
    """Get translated string, applying RTL fix for Arabic."""
    val = TEXT[LANG].get(key, key)
    if LANG == "ar" and isinstance(val, str):
        return rtl(val)
    return val

def Tgames():
    """Get games list with RTL-fixed strings for Arabic."""
    games = TEXT[LANG]["games"]
    if LANG == "ar":
        return [{"title": rtl(g["title"]), "desc": rtl(g["desc"])} for g in games]
    return games

# =========================================================
# PATHS
# =========================================================
BASE = os.path.dirname(os.path.abspath(__file__))

MUSIC_FILE = resolve_main_music_path() or os.path.join(
    BASE,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
)

# Ambient sound files
RAIN_FILE = resolve_existing_file(BASE, "rain.mp4a")
OCEAN_FILE = resolve_existing_file(BASE, "ocean-waves.mp4a")
FOREST_FILE = resolve_existing_file(BASE, "fire.mp4a")

GAMES = [
    {"icon":"🎨","color":"#FF6B6B","hover":"#FF4444",
     "script":os.path.join(BASE,"ColorGame.py"),"cwd":BASE},
    {"icon":"🐾","color":"#4ECDC4","hover":"#2DB5AC",
     "script":os.path.join(BASE,"AnimalsGame","AnimalGame.py"),
     "cwd":os.path.join(BASE,"AnimalsGame")},
    {"icon":"😊","color":"#A78BFA","hover":"#8B5CF6",
     "script":os.path.join(BASE,"EmotionGame","main.py"),
     "cwd":os.path.join(BASE,"EmotionGame")},
    {"icon":"🍎","color":"#6EE7B7","hover":"#34D399",
     "script":os.path.join(BASE,"FruitsVegetabalesGame","main.py"),
     "cwd":os.path.join(BASE,"FruitsVegetabalesGame")},
    {"icon":"🃏","color":"#FCD34D","hover":"#F59E0B",
     "script":os.path.join(BASE,"MatchingGame","matchingGame.py"),
     "cwd":os.path.join(BASE,"MatchingGame")},
    {"icon":"🖍️","color":"#FB923C","hover":"#EA580C",
     "script":os.path.join(BASE,"DrawingGame","drawingGame.py"),
     "cwd":os.path.join(BASE,"DrawingGame")},
]

# =========================================================
# THEMES
# =========================================================
THEMES = {
    "light": {"bg":"#F0F4FF","header_bg":"#1E3A5F","header_fg":"#FFFFFF",
              "card_bg":"#FFFFFF","card_shadow":"#CBD5E1",
              "title_fg":"#1E293B","desc_fg":"#64748B",
              "btn_fg":"#FFFFFF","sub_fg":"#94A3B8","ctrl_bg":"#E2E8F0"},
    "dark":  {"bg":"#0F172A","header_bg":"#1E293B","header_fg":"#E2E8F0",
              "card_bg":"#1E293B","card_shadow":"#0F172A",
              "title_fg":"#F1F5F9","desc_fg":"#94A3B8",
              "btn_fg":"#FFFFFF","sub_fg":"#334155","ctrl_bg":"#0F172A"},
}

is_dark = False
def th(): return THEMES["dark" if is_dark else "light"]


def rtl(text):
    # Simple placeholder for Arabic handling without extra dependencies.
    return text


def init_music(music_path):
    """Initialize main background music and set ambient file paths."""
    set_ambient_files(RAIN_FILE, OCEAN_FILE, FOREST_FILE)
    start_background_music(music_path, volume=0.4)


def add_music_bar(parent, bg, fg):
    """Create enhanced music control bar with ambient sounds."""
    return create_music_controls(parent, bg=bg, fg=fg)

# =========================================================
# LAUNCH GAME
# =========================================================
def launch_game(idx):
    game = GAMES[idx]
    env  = os.environ.copy()
    env["ROBOT_LANG"] = LANG
    existing = env.get("PYTHONPATH","")
    env["PYTHONPATH"] = BASE + (os.pathsep + existing if existing else "")
    try:
        subprocess.Popen([sys.executable, game["script"]], cwd=game["cwd"], env=env)
    except Exception as e:
        print(f"[ERROR] {e}")

# =========================================================
# HOVER
# =========================================================
def on_enter(frame, game, play_btn):
    frame.config(bg=game["color"])
    for w in frame.winfo_children():
        try: w.config(bg=game["color"])
        except: pass
    play_btn.config(bg=game["hover"])

def on_leave(frame, game, play_btn):
    t = th()
    frame.config(bg=t["card_bg"])
    for w in frame.winfo_children():
        try: w.config(bg=t["card_bg"])
        except: pass
    play_btn.config(bg=game["color"])

# =========================================================
# BUILD UI
# =========================================================
def build_ui():
    for w in root.winfo_children(): w.destroy()
    t = th()
    root.configure(bg=t["bg"])

    # ── HEADER (two rows: title+buttons, then full-width music strip) ──
    # Packing the wide music bar in the same row as the title pushes it off-screen.
    header = tk.Frame(root, bg=t["header_bg"])
    header.pack(fill="x")

    top_row = tk.Frame(header, bg=t["header_bg"], pady=12)
    top_row.pack(fill="x")

    tk.Label(top_row, text="🤖  " + T("header"),
        font=("Comic Sans MS",28,"bold"),
        bg=t["header_bg"], fg=t["header_fg"]).pack(side="left", padx=24)

    # Right side — built right to left
    tk.Button(top_row, text="✕ " + T("exit"),
        font=("Comic Sans MS",14,"bold"), bg="#EF4444", fg="white",
        relief="flat", padx=12, pady=5, cursor="hand2",
        command=on_exit).pack(side="right", padx=10)

    tk.Button(top_row, text="🔍",
        font=("Comic Sans MS",12), bg="#0891B2", fg="white",
        relief="flat", padx=8, pady=5, cursor="hand2",
        command=diagnose_audio).pack(side="right", padx=4)

    tk.Button(top_row,
        text=("🌙 "+T("dark")) if not is_dark else ("☀ "+T("light")),
        font=("Comic Sans MS",13,"bold"), bg="#334155", fg="#E2E8F0",
        relief="flat", padx=12, pady=5, cursor="hand2",
        command=toggle_theme).pack(side="right", padx=4)

    tk.Button(top_row, text="🌐 " + T("lang_btn"),
        font=("Comic Sans MS",13,"bold"), bg="#1565C0", fg="white",
        relief="flat", padx=12, pady=5, cursor="hand2",
        command=toggle_lang).pack(side="right", padx=4)

    # Music: a small button in the top bar; expands/collapses the music panel.
    def toggle_music_panel():
        if music_strip.winfo_ismapped():
            music_strip.pack_forget()
        else:
            music_strip.pack(fill="x")

    music_btn = tk.Button(
        top_row,
        text="🎵 Music",
        font=("Comic Sans MS", 12, "bold"),
        bg="#6366F1",
        fg="white",
        relief="flat",
        padx=12,
        pady=5,
        cursor="hand2",
        command=toggle_music_panel,
    )
    music_btn.pack(side="right", padx=4)

    music_strip = tk.Frame(header, bg=t["ctrl_bg"], pady=6)
    bar = add_music_bar(music_strip, bg=t["ctrl_bg"], fg="white")
    bar.pack(fill="x", padx=12, pady=(0, 4))
    # Keep pack order stable but hidden initially.
    music_strip.pack(fill="x")
    music_strip.pack_forget()

    # ── SUBTITLE ────────────────────────────────────────
    tk.Label(root, text=T("subtitle"),
        font=("Comic Sans MS",17), bg=t["bg"], fg=t["desc_fg"]).pack(pady=(14,2))

    # ── CARD GRID ───────────────────────────────────────
    grid = tk.Frame(root, bg=t["bg"])
    grid.pack(expand=True, pady=8)

    games_text = Tgames()

    for idx, (game, ginfo) in enumerate(zip(GAMES, games_text)):
        row = idx // 3
        col = idx % 3

        card = tk.Frame(grid, bg=t["card_bg"], bd=0,
            highlightthickness=3, highlightbackground=t["card_shadow"],
            padx=22, pady=20, cursor="hand2")
        card.grid(row=row, column=col, padx=22, pady=16, sticky="nsew")

        tk.Label(card, text=game["icon"],
            font=("Segoe UI Emoji",48), bg=t["card_bg"]).pack()

        tk.Label(card, text=ginfo["title"],
            font=("Comic Sans MS",19,"bold"),
            bg=t["card_bg"], fg=t["title_fg"]).pack(pady=(6,0))

        tk.Label(card, text=ginfo["desc"],
            font=("Comic Sans MS",12),
            bg=t["card_bg"], fg=t["desc_fg"], wraplength=200).pack(pady=(2,12))

        play_btn = tk.Button(card,
            text="▶  " + T("play"),
            font=("Comic Sans MS",15,"bold"),
            bg=game["color"], fg=t["btn_fg"],
            relief="flat", padx=20, pady=7, cursor="hand2",
            command=lambda i=idx: launch_game(i))
        play_btn.pack()

        def _bind(widget, g=game, c=card, pb=play_btn):
            widget.bind("<Enter>", lambda e,fr=c,gm=g,p=pb: on_enter(fr,gm,p))
            widget.bind("<Leave>", lambda e,fr=c,gm=g,p=pb: on_leave(fr,gm,p))

        _bind(card)
        for child in card.winfo_children():
            _bind(child)

    # ── FOOTER ──────────────────────────────────────────
    tk.Label(root, text=T("footer"),
        font=("Comic Sans MS",11), bg=t["bg"], fg=t["sub_fg"]).pack(side="bottom", pady=8)

# =========================================================
# TOGGLE
# =========================================================
def toggle_theme():
    global is_dark
    is_dark = not is_dark
    build_ui()

def toggle_lang():
    global LANG
    LANG = "ar" if LANG == "en" else "en"
    build_ui()
    speak(TEXT[LANG]["header"])

def on_exit():
    stop_background_music()
    root.destroy()

# =========================================================
# MAIN
# =========================================================
root = tk.Tk()
root.title("Robot Learning Games")
root.attributes("-fullscreen", True)
root.bind("<Escape>", lambda e: on_exit())

build_ui()
init_music(MUSIC_FILE)
root.mainloop()
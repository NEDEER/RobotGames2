import tkinter as tk
import random
import os

from audio_controller import create_music_controls, start_background_music, resolve_existing_file
from robot_voice import speak

# -------------------------
# TEXT TO SPEECH SYSTEM
# -------------------------

_BASE = os.path.dirname(__file__)
MUSIC_PATH = resolve_existing_file(
    _BASE,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
) or os.path.join(
    _BASE,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
)


# -------------------------
# GAME DATA
# -------------------------

colors = ["red", "blue", "green", "yellow"]

score = 0
correct_color = ""

is_dark_mode = False

THEMES = {
    "light": {
        "bg": "#FFF8E7",
        "panel": "#FFF2CC",
        "text": "#1F2937",
        "muted": "#374151",
        "good": "#16A34A",
        "bad": "#DC2626",
        "button_bg": "#FFFFFF"
    },
    "dark": {
        "bg": "#0B1220",
        "panel": "#111A2E",
        "text": "#E5E7EB",
        "muted": "#CBD5E1",
        "good": "#4ADE80",
        "bad": "#F87171",
        "button_bg": "#0F172A"
    }
}


def theme():
    return THEMES["dark" if is_dark_mode else "light"]


# -------------------------
# APPLY THEME
# -------------------------

def apply_theme():
    t = theme()
    root.configure(bg=t["bg"])
    top_frame.configure(bg=t["panel"])
    buttons_frame.configure(bg=t["bg"])
    score_label.configure(bg=t["panel"], fg=t["text"])
    question_label.configure(bg=t["bg"], fg=t["text"])
    feedback_label.configure(bg=t["bg"])
    dark_button.configure(
        text="🌙 Dark" if not is_dark_mode else "☀ Light",
        bg=t["button_bg"],
        fg=t["text"]
    )


# -------------------------
# NEW QUESTION
# -------------------------

def new_question():
    global correct_color

    correct_color = random.choice(colors)

    question_label.config(text=f"Touch the color: {correct_color.upper()}")
    feedback_label.config(text="")

    speak(f"Find the color {correct_color}")

    options = random.sample(colors, 3)
    if correct_color not in options:
        options[0] = correct_color
    random.shuffle(options)

    for i in range(3):
        buttons[i].config(
            bg=options[i],
            text=options[i].upper(),
            fg="white" if options[i] in ["red", "blue", "green"] else "black",
            command=lambda c=options[i]: check_answer(c)
        )


# -------------------------
# CHECK ANSWER
# -------------------------

def check_answer(color):
    global score

    if color == correct_color:
        score += 1
        feedback_label.config(text="✔ Correct!", fg=theme()["good"])
        speak("Correct! Good job!")
    else:
        feedback_label.config(text="✖ Try again", fg=theme()["bad"])
        speak("Try again")

    score_label.config(text=f"Score: {score}")
    root.after(1500, new_question)


# -------------------------
# DARK MODE
# -------------------------

def toggle_dark():
    global is_dark_mode
    is_dark_mode = not is_dark_mode
    apply_theme()


# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("Color Learning Game")
root.attributes("-fullscreen", True)
root.bind("<Escape>", lambda e: root.destroy())
root.configure(bg=theme()["bg"])
start_background_music(MUSIC_PATH, volume=0.4)

# -------------------------
# TOP BAR
# -------------------------

top_frame = tk.Frame(root, bg=theme()["panel"])
top_frame.pack(fill="x", pady=10)

score_label = tk.Label(
    top_frame,
    text="Score: 0",
    font=("Comic Sans MS", 24, "bold"),
    bg=theme()["panel"],
    fg=theme()["text"]
)
score_label.pack(side="left", padx=20)

dark_button = tk.Button(
    top_frame,
    text="🌙 Dark",
    font=("Comic Sans MS", 16, "bold"),
    width=8,
    command=toggle_dark
)
dark_button.pack(side="right", padx=10)

music_panel = tk.Frame(root, bg=theme()["panel"])

music_controls = create_music_controls(music_panel, bg=theme()["panel"], fg=theme()["text"])
music_controls.pack(fill="x")

def toggle_music_panel():
    if music_panel.winfo_ismapped():
        music_panel.pack_forget()
    else:
        music_panel.pack(fill="x", padx=0, pady=(0, 10))

# small button in top bar
music_btn = tk.Button(
    top_frame,
    text="🎵 Music",
    font=("Comic Sans MS", 14, "bold"),
    bg="#6366F1",
    fg="white",
    relief="flat",
    padx=10,
    pady=5,
    command=toggle_music_panel,
)
music_btn.pack(side="right", padx=10)

# keep pack order stable but hidden initially
music_panel.pack(fill="x")
music_panel.pack_forget()

exit_button = tk.Button(
    top_frame,
    text="EXIT",
    font=("Comic Sans MS", 16, "bold"),
    bg="#ff4d4d",
    fg="white",
    width=6,
    command=root.destroy
)
exit_button.pack(side="right", padx=20)

# -------------------------
# QUESTION
# -------------------------

question_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 42, "bold"),
    bg=theme()["bg"],
    fg=theme()["text"]
)
question_label.pack(pady=40)

# -------------------------
# COLOR BUTTONS
# -------------------------

buttons_frame = tk.Frame(root, bg=theme()["bg"])
buttons_frame.pack(pady=20)

buttons = []
for i in range(3):
    btn = tk.Button(
        buttons_frame,
        width=12,
        height=6,
        bd=4,
        relief="raised",
        font=("Comic Sans MS", 22, "bold")
    )
    btn.grid(row=0, column=i, padx=30)
    buttons.append(btn)

# -------------------------
# FEEDBACK
# -------------------------

feedback_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 32, "bold"),
    bg=theme()["bg"]
)
feedback_label.pack(pady=30)

# -------------------------
# START GAME
# -------------------------

apply_theme()
new_question()

root.mainloop()
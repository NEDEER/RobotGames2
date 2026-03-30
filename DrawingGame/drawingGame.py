import tkinter as tk
from tkinter import Canvas
import random
import math
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from audio_controller import create_music_controls, start_background_music, resolve_existing_file
from robot_voice import speak

MAIN_MUSIC_PATH = resolve_existing_file(
    ROOT_DIR,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
) or os.path.join(
    ROOT_DIR,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
)

# -------------------------
# DRAWINGS DEFINITION
# Each drawing is a function that draws on a given canvas
# at a given center (cx, cy) with a given scale
# -------------------------

LEVELS = {
    1: ["Circle", "Square", "Triangle", "Line"],
    2: ["Smiley Face", "Sun", "House"],
    3: ["Fish", "Tree", "Car"],
}

# Flatten all drawings in order
ALL_DRAWINGS = [d for level in sorted(LEVELS) for d in LEVELS[level]]

LEVEL_COLORS = {
    1: "#4FC3F7",   # sky blue
    2: "#FFB74D",   # warm orange
    3: "#81C784",   # soft green
}

LEVEL_NAMES = {
    1: "⭐ Level 1 — Beginner",
    2: "⭐⭐ Level 2 — Shapes",
    3: "⭐⭐⭐ Level 3 — Objects",
}

# ---- Reference drawing functions (draw on a tk Canvas) ----

def draw_circle(c, cx, cy, s):
    r = 70 * s
    c.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#2196F3", width=5*s, fill="")

def draw_square(c, cx, cy, s):
    r = 65 * s
    c.create_rectangle(cx-r, cy-r, cx+r, cy+r, outline="#E91E63", width=5*s, fill="")

def draw_triangle(c, cx, cy, s):
    r = 75 * s
    pts = [cx, cy - r, cx - r*0.9, cy + r*0.7, cx + r*0.9, cy + r*0.7]
    c.create_polygon(pts, outline="#9C27B0", width=5*s, fill="")

def draw_line(c, cx, cy, s):
    l = 80 * s
    c.create_line(cx-l, cy, cx+l, cy, fill="#FF5722", width=6*s, capstyle="round")

def draw_smiley(c, cx, cy, s):
    r = 65 * s
    # Face
    c.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#FFC107", width=5*s, fill="")
    # Eyes
    ew = 8 * s
    c.create_oval(cx-28*s-ew, cy-20*s-ew, cx-28*s+ew, cy-20*s+ew, fill="#FFC107", outline="#333", width=3*s)
    c.create_oval(cx+28*s-ew, cy-20*s-ew, cx+28*s+ew, cy-20*s+ew, fill="#FFC107", outline="#333", width=3*s)
    # Smile arc (drawn as arc)
    c.create_arc(cx-35*s, cy-10*s, cx+35*s, cy+45*s, start=200, extent=140, style="arc", outline="#333", width=4*s)

def draw_sun(c, cx, cy, s):
    r = 40 * s
    c.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#FFC107", width=5*s, fill="")
    ray_len = 25 * s
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        x1 = cx + (r+4)*math.cos(rad)
        y1 = cy + (r+4)*math.sin(rad)
        x2 = cx + (r+ray_len)*math.cos(rad)
        y2 = cy + (r+ray_len)*math.sin(rad)
        c.create_line(x1, y1, x2, y2, fill="#FF9800", width=4*s, capstyle="round")

def draw_house(c, cx, cy, s):
    # Body (square)
    bw = 60 * s
    bh = 55 * s
    top_y = cy - 5 * s
    c.create_rectangle(cx-bw, top_y, cx+bw, top_y+bh*1.4, outline="#795548", width=5*s, fill="")
    # Roof (triangle)
    rh = 55 * s
    pts = [cx-bw-8*s, top_y, cx+bw+8*s, top_y, cx, top_y-rh]
    c.create_polygon(pts, outline="#F44336", width=5*s, fill="")
    # Door
    dw = 20*s; dh = 35*s
    c.create_rectangle(cx-dw, top_y+bh*1.4-dh, cx+dw, top_y+bh*1.4, outline="#5D4037", width=3*s, fill="")

def draw_fish(c, cx, cy, s):
    # Body (oval)
    c.create_oval(cx-65*s, cy-30*s, cx+30*s, cy+30*s, outline="#00BCD4", width=5*s, fill="")
    # Tail (triangle)
    pts = [cx+28*s, cy-30*s, cx+80*s, cy-50*s, cx+80*s, cy+50*s, cx+28*s, cy+30*s]
    c.create_polygon(pts, outline="#00BCD4", width=5*s, fill="")
    # Eye
    er = 7*s
    c.create_oval(cx-40*s-er, cy-10*s-er, cx-40*s+er, cy-10*s+er, fill="#00BCD4", outline="#333", width=3*s)

def draw_tree(c, cx, cy, s):
    # Trunk
    c.create_rectangle(cx-12*s, cy+20*s, cx+12*s, cy+80*s, outline="#795548", width=5*s, fill="")
    # Canopy layers
    for i, (yw, yb) in enumerate([(70, -70), (55, -20), (45, 25)]):
        pts = [cx-yw*s, yb*s+cy, cx+yw*s, yb*s+cy, cx, (yb-65)*s+cy]
        c.create_polygon(pts, outline="#388E3C", width=4*s, fill="")

def draw_car(c, cx, cy, s):
    # Body
    c.create_rectangle(cx-80*s, cy-10*s, cx+80*s, cy+35*s, outline="#1565C0", width=5*s, fill="")
    # Roof/cabin
    c.create_rectangle(cx-45*s, cy-45*s, cx+45*s, cy-10*s, outline="#1565C0", width=5*s, fill="")
    # Wheels
    for wx in [-50*s, 50*s]:
        wr = 20*s
        c.create_oval(cx+wx-wr, cy+20*s, cx+wx+wr, cy+20*s+wr*2, outline="#333", width=4*s, fill="")
    # Window
    c.create_rectangle(cx-35*s, cy-40*s, cx+35*s, cy-15*s, outline="#90CAF9", width=3*s, fill="")

DRAW_FUNCTIONS = {
    "Circle":       draw_circle,
    "Square":       draw_square,
    "Triangle":     draw_triangle,
    "Line":         draw_line,
    "Smiley Face":  draw_smiley,
    "Sun":          draw_sun,
    "House":        draw_house,
    "Fish":         draw_fish,
    "Tree":         draw_tree,
    "Car":          draw_car,
}

ENCOURAGE_PHRASES = [
    "Wow, great drawing!",
    "You are doing amazing!",
    "Fantastic effort!",
    "I love your drawing!",
    "You are a real artist!",
    "Beautiful! Keep going!",
]

# -------------------------
# GAME STATE
# -------------------------

current_drawing = ""
current_level   = 1
score           = 0
is_drawing      = False
last_x = last_y = None

# Deck per level
_deck = []

def _next_drawing():
    global _deck
    level_drawings = LEVELS[current_level]
    if not _deck:
        _deck = level_drawings[:]
        random.shuffle(_deck)
    return _deck.pop()

# -------------------------
# CANVAS DRAWING (child)
# -------------------------

def start_draw(event):
    global is_drawing, last_x, last_y
    is_drawing = True
    last_x, last_y = event.x, event.y

def do_draw(event):
    global last_x, last_y
    if is_drawing and last_x is not None:
        draw_canvas.create_line(
            last_x, last_y, event.x, event.y,
            fill=brush_color.get(), width=int(brush_size.get()),
            capstyle="round", smooth=True
        )
        last_x, last_y = event.x, event.y

def stop_draw(event):
    global is_drawing, last_x, last_y
    is_drawing = False
    last_x = last_y = None

def clear_canvas():
    draw_canvas.delete("all")
    feedback_label.config(text="")

def encourage():
    phrase = random.choice(ENCOURAGE_PHRASES)
    feedback_label.config(text=f"✔ {phrase}", fg="#388E3C")
    speak(phrase)
    score_var.set(score_var.get() + 1)
    score_label.config(text=f"Score: {score_var.get()}")

def try_again():
    feedback_label.config(text="✖ Try again! You can do it!", fg="#E53935")
    speak("Try again! You can do it!")

# -------------------------
# NEW QUESTION
# -------------------------

def new_question():
    global current_drawing, _deck
    _deck = []
    current_drawing = _next_drawing()

    # Update reference canvas
    ref_canvas.delete("all")
    fn = DRAW_FUNCTIONS[current_drawing]
    fn(ref_canvas, REF_SIZE//2, REF_SIZE//2, 1.0)

    # Clear drawing area
    draw_canvas.delete("all")
    feedback_label.config(text="")

    # Update label
    drawing_name_label.config(text=f"Draw: {current_drawing}")
    speak(f"Try to draw a {current_drawing}!")

def set_level(lvl):
    global current_level, _deck
    current_level = lvl
    _deck = []
    level_label.config(text=LEVEL_NAMES[lvl])
    new_question()

# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("Drawing Game")
root.attributes("-fullscreen", True)
root.configure(bg="#FFFDE7")
root.bind("<Escape>", lambda e: root.destroy())
start_background_music(MAIN_MUSIC_PATH, volume=0.4)

score_var = tk.IntVar(value=0)

REF_SIZE  = 280
DRAW_SIZE = 420

# -------------------------
# TOP BAR
# -------------------------

top_frame = tk.Frame(root, bg="#FFFDE7")
top_frame.pack(fill="x", pady=8)

score_label = tk.Label(
    top_frame, text="Score: 0",
    font=("Comic Sans MS", 22, "bold"),
    bg="#FFFDE7", fg="#388E3C"
)
score_label.pack(side="left", padx=20)

title_label = tk.Label(
    top_frame, text="🎨 Drawing Game 🖍️",
    font=("Comic Sans MS", 24, "bold"),
    bg="#FFFDE7", fg="#E65100"
)
title_label.pack(side="left", expand=True)

music_panel = tk.Frame(root, bg="#FFFDE7")
music_controls = create_music_controls(music_panel, bg="#FFFDE7")
music_controls.pack(fill="x")

def toggle_music_panel():
    if music_panel.winfo_ismapped():
        music_panel.pack_forget()
    else:
        music_panel.pack(fill="x", pady=(0, 10))

music_btn = tk.Button(
    top_frame,
    text="🎵 Music",
    font=("Comic Sans MS", 14, "bold"),
    bg="#6366F1",
    fg="white",
    relief="flat",
    padx=10,
    pady=5,
    cursor="hand2",
    command=toggle_music_panel,
)
music_btn.pack(side="right", padx=8)

music_panel.pack(fill="x")
music_panel.pack_forget()

exit_btn = tk.Button(
    top_frame, text="EXIT",
    font=("Comic Sans MS", 14, "bold"),
    bg="red", fg="white", command=root.destroy
)
exit_btn.pack(side="right", padx=20)

# -------------------------
# LEVEL SELECTOR
# -------------------------

level_frame = tk.Frame(root, bg="#FFFDE7")
level_frame.pack(pady=4)

level_label = tk.Label(
    level_frame, text=LEVEL_NAMES[1],
    font=("Comic Sans MS", 16, "bold"),
    bg="#FFFDE7", fg="#1A237E"
)
level_label.pack(side="left", padx=20)

for lvl, color in LEVEL_COLORS.items():
    tk.Button(
        level_frame,
        text=f"Level {lvl}",
        font=("Comic Sans MS", 13, "bold"),
        bg=color, fg="white",
        padx=12, pady=4,
        command=lambda l=lvl: set_level(l)
    ).pack(side="left", padx=8)

# -------------------------
# DRAWING NAME
# -------------------------

drawing_name_label = tk.Label(
    root, text="",
    font=("Comic Sans MS", 28, "bold"),
    bg="#FFFDE7", fg="#6A1B9A"
)
drawing_name_label.pack(pady=6)

# -------------------------
# MAIN AREA: reference + drawing canvas side by side
# -------------------------

main_frame = tk.Frame(root, bg="#FFFDE7")
main_frame.pack(pady=5)

# --- Reference canvas (left) ---
ref_frame = tk.Frame(main_frame, bg="#FFFDE7")
ref_frame.grid(row=0, column=0, padx=30)

tk.Label(
    ref_frame, text="Example",
    font=("Comic Sans MS", 16, "bold"),
    bg="#FFFDE7", fg="#555"
).pack()

ref_canvas = Canvas(
    ref_frame,
    width=REF_SIZE, height=REF_SIZE,
    bg="white", relief="solid", bd=3,
    highlightthickness=0
)
ref_canvas.pack()

# --- Drawing canvas (right) ---
draw_frame = tk.Frame(main_frame, bg="#FFFDE7")
draw_frame.grid(row=0, column=1, padx=30)

tk.Label(
    draw_frame, text="Your Drawing",
    font=("Comic Sans MS", 16, "bold"),
    bg="#FFFDE7", fg="#555"
).pack()

draw_canvas = Canvas(
    draw_frame,
    width=DRAW_SIZE, height=DRAW_SIZE,
    bg="white", relief="solid", bd=3,
    cursor="pencil", highlightthickness=0
)
draw_canvas.pack()

draw_canvas.bind("<ButtonPress-1>",   start_draw)
draw_canvas.bind("<B1-Motion>",       do_draw)
draw_canvas.bind("<ButtonRelease-1>", stop_draw)

# -------------------------
# BRUSH CONTROLS
# -------------------------

brush_frame = tk.Frame(root, bg="#FFFDE7")
brush_frame.pack(pady=6)

tk.Label(brush_frame, text="Brush size:",
         font=("Comic Sans MS", 13), bg="#FFFDE7").pack(side="left", padx=8)

brush_size = tk.Scale(
    brush_frame, from_=2, to=20, orient="horizontal",
    font=("Comic Sans MS", 11), bg="#FFFDE7", length=140
)
brush_size.set(6)
brush_size.pack(side="left", padx=8)

tk.Label(brush_frame, text="Color:",
         font=("Comic Sans MS", 13), bg="#FFFDE7").pack(side="left", padx=8)

brush_color = tk.StringVar(value="#1565C0")

COLORS = ["#1565C0","#E53935","#388E3C","#F57F17","#6A1B9A","#000000","#FF7043"]
for col in COLORS:
    tk.Button(
        brush_frame, bg=col, width=2, height=1,
        relief="raised", bd=3,
        command=lambda c=col: brush_color.set(c)
    ).pack(side="left", padx=3)

# -------------------------
# ACTION BUTTONS
# -------------------------

btn_frame = tk.Frame(root, bg="#FFFDE7")
btn_frame.pack(pady=8)

tk.Button(
    btn_frame, text="✔ Good Job!",
    font=("Comic Sans MS", 16, "bold"),
    bg="#4CAF50", fg="white",
    padx=16, pady=8,
    command=encourage
).pack(side="left", padx=15)

tk.Button(
    btn_frame, text="✖ Try Again",
    font=("Comic Sans MS", 16, "bold"),
    bg="#EF5350", fg="white",
    padx=16, pady=8,
    command=try_again
).pack(side="left", padx=15)

tk.Button(
    btn_frame, text="🗑 Clear",
    font=("Comic Sans MS", 16, "bold"),
    bg="#90A4AE", fg="white",
    padx=16, pady=8,
    command=clear_canvas
).pack(side="left", padx=15)

tk.Button(
    btn_frame, text="➡ Next",
    font=("Comic Sans MS", 16, "bold"),
    bg="#5C6BC0", fg="white",
    padx=16, pady=8,
    command=new_question
).pack(side="left", padx=15)

tk.Button(
    btn_frame, text="🔊 Repeat",
    font=("Comic Sans MS", 16, "bold"),
    bg="#26A69A", fg="white",
    padx=16, pady=8,
    command=lambda: speak(f"Try to draw a {current_drawing}!")
).pack(side="left", padx=15)

# -------------------------
# FEEDBACK
# -------------------------

feedback_label = tk.Label(
    root, text="",
    font=("Comic Sans MS", 24, "bold"),
    bg="#FFFDE7"
)
feedback_label.pack(pady=8)

# -------------------------
# START
# -------------------------

new_question()
root.mainloop()
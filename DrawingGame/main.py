import tkinter as tk
from tkinter import Canvas
import random
import math
from robot_voice import speak

# -------------------------
# DRAWINGS DEFINITION
# Each drawing is a function that draws on a given canvas
# at a given center (cx, cy) with a given scale
# -------------------------

# Each level is ordered from easiest → hardest
# Next button goes through them IN ORDER, no shuffle
LEVELS = {
    1: ["Line", "Triangle", "Rectangle", "Square",
        "Circle", "Diamond", "Star", "Cross"],
    2: ["Sun", "Cloud", "Moon", "Heart",
        "Smiley Face", "Balloon", "Flower", "House"],
    3: ["Fish", "Bird", "Boat", "Tree",
        "Car", "Snail", "Cactus", "Butterfly"],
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

def draw_rectangle(c, cx, cy, s):
    c.create_rectangle(cx-85*s, cy-45*s, cx+85*s, cy+45*s, outline="#00897B", width=5*s, fill="")

def draw_diamond(c, cx, cy, s):
    r = 75*s
    pts = [cx, cy-r, cx+r*0.7, cy, cx, cy+r, cx-r*0.7, cy]
    c.create_polygon(pts, outline="#E91E63", width=5*s, fill="")

def draw_star(c, cx, cy, s):
    outer, inner = 75*s, 32*s
    pts = []
    for i in range(10):
        angle = math.radians(i * 36 - 90)
        r = outer if i % 2 == 0 else inner
        pts += [cx + r*math.cos(angle), cy + r*math.sin(angle)]
    c.create_polygon(pts, outline="#FFC107", width=5*s, fill="")

def draw_cross(c, cx, cy, s):
    t = 20*s; l = 70*s
    c.create_rectangle(cx-t, cy-l, cx+t, cy+l, outline="#F44336", width=5*s, fill="")
    c.create_rectangle(cx-l, cy-t, cx+l, cy+t, outline="#F44336", width=5*s, fill="")

def draw_heart(c, cx, cy, s):
    # Two arcs + lines meeting at bottom
    c.create_arc(cx-60*s, cy-55*s, cx,     cy+10*s, start=0,   extent=180, style="arc", outline="#E91E63", width=5*s)
    c.create_arc(cx,      cy-55*s, cx+60*s, cy+10*s, start=0,  extent=180, style="arc", outline="#E91E63", width=5*s)
    c.create_line(cx-60*s, cy-20*s, cx, cy+65*s, fill="#E91E63", width=5*s)
    c.create_line(cx+60*s, cy-20*s, cx, cy+65*s, fill="#E91E63", width=5*s)

def draw_cloud(c, cx, cy, s):
    for dx, dy, r in [(-40,10,28), (-15,-10,36), (20,-12,32), (50,8,25)]:
        c.create_oval(cx+dx*s-r*s, cy+dy*s-r*s, cx+dx*s+r*s, cy+dy*s+r*s,
                      outline="#90CAF9", width=5*s, fill="")

def draw_flower(c, cx, cy, s):
    pr = 22*s
    for angle in range(0, 360, 60):
        rad = math.radians(angle)
        px = cx + 42*s*math.cos(rad)
        py = cy + 42*s*math.sin(rad)
        c.create_oval(px-pr, py-pr, px+pr, py+pr, outline="#FF80AB", width=4*s, fill="")
    cr = 20*s
    c.create_oval(cx-cr, cy-cr, cx+cr, cy+cr, outline="#FFC107", width=4*s, fill="")

def draw_moon(c, cx, cy, s):
    # Crescent: big circle minus small circle trick using arcs
    c.create_arc(cx-60*s, cy-70*s, cx+60*s, cy+70*s, start=50, extent=260,
                 style="arc", outline="#FFC107", width=5*s)
    c.create_line(cx+2*s, cy-69*s, cx-28*s, cy-45*s, fill="#FFFDE7", width=6*s)
    c.create_line(cx-28*s, cy-45*s, cx-45*s, cy+10*s, fill="#FFFDE7", width=6*s)
    c.create_line(cx-45*s, cy+10*s, cx-10*s, cy+68*s, fill="#FFFDE7", width=6*s)

def draw_balloon(c, cx, cy, s):
    # Balloon oval
    c.create_oval(cx-45*s, cy-75*s, cx+45*s, cy+35*s, outline="#EF5350", width=5*s, fill="")
    # Knot
    c.create_oval(cx-7*s, cy+33*s, cx+7*s, cy+47*s, outline="#EF5350", width=4*s, fill="")
    # String (wavy line)
    pts = []
    for i in range(10):
        yt = cy+47*s + i*8*s
        xt = cx + (10 if i%2==0 else -10)*s
        pts += [xt, yt]
    c.create_line(pts, fill="#B71C1C", width=3*s, smooth=True)

def draw_boat(c, cx, cy, s):
    # Hull
    pts = [cx-80*s, cy, cx-60*s, cy+50*s, cx+60*s, cy+50*s, cx+80*s, cy]
    c.create_polygon(pts, outline="#1565C0", width=5*s, fill="")
    # Sail
    sail_pts = [cx, cy-75*s, cx, cy, cx+65*s, cy]
    c.create_polygon(sail_pts, outline="#EF5350", width=5*s, fill="")
    # Mast
    c.create_line(cx, cy-78*s, cx, cy+2*s, fill="#795548", width=5*s)

def draw_bird(c, cx, cy, s):
    # Body (oval)
    c.create_oval(cx-45*s, cy-18*s, cx+45*s, cy+18*s, outline="#FF7043", width=5*s, fill="")
    # Head
    c.create_oval(cx+30*s, cy-30*s, cx+65*s, cy+5*s, outline="#FF7043", width=5*s, fill="")
    # Wing
    pts = [cx-10*s, cy-15*s, cx-75*s, cy-55*s, cx-60*s, cy+5*s]
    c.create_polygon(pts, outline="#FF7043", width=5*s, fill="")
    # Beak
    c.create_line(cx+64*s, cy-15*s, cx+85*s, cy-8*s, fill="#FFC107", width=4*s)
    # Eye
    er = 5*s
    c.create_oval(cx+45*s-er, cy-20*s-er, cx+45*s+er, cy-20*s+er, fill="#FF7043", outline="#333", width=3*s)

def draw_butterfly(c, cx, cy, s):
    # Top wings
    c.create_oval(cx-70*s, cy-65*s, cx-5*s,  cy+5*s,  outline="#AB47BC", width=5*s, fill="")
    c.create_oval(cx+5*s,  cy-65*s, cx+70*s, cy+5*s,  outline="#AB47BC", width=5*s, fill="")
    # Bottom wings (smaller)
    c.create_oval(cx-55*s, cy+5*s,  cx-5*s,  cy+55*s, outline="#CE93D8", width=4*s, fill="")
    c.create_oval(cx+5*s,  cy+5*s,  cx+55*s, cy+55*s, outline="#CE93D8", width=4*s, fill="")
    # Body
    c.create_oval(cx-8*s, cy-60*s, cx+8*s, cy+60*s, outline="#6A1B9A", width=4*s, fill="")
    # Antennae
    c.create_line(cx, cy-58*s, cx-30*s, cy-90*s, fill="#6A1B9A", width=3*s)
    c.create_line(cx, cy-58*s, cx+30*s, cy-90*s, fill="#6A1B9A", width=3*s)
    c.create_oval(cx-35*s-5*s, cy-95*s-5*s, cx-35*s+5*s, cy-95*s+5*s, fill="#6A1B9A", outline="")
    c.create_oval(cx+35*s-5*s, cy-95*s-5*s, cx+35*s+5*s, cy-95*s+5*s, fill="#6A1B9A", outline="")

def draw_snail(c, cx, cy, s):
    # Shell (spiral via arc)
    c.create_oval(cx-10*s, cy-55*s, cx+70*s, cy+25*s, outline="#FF8F00", width=5*s, fill="")
    c.create_oval(cx+10*s, cy-35*s, cx+55*s, cy+10*s, outline="#FFA000", width=3*s, fill="")
    # Body
    c.create_oval(cx-65*s, cy+10*s, cx+50*s, cy+55*s, outline="#8D6E63", width=5*s, fill="")
    # Head
    c.create_oval(cx-80*s, cy-15*s, cx-40*s, cy+25*s, outline="#8D6E63", width=5*s, fill="")
    # Antennae
    c.create_line(cx-70*s, cy-13*s, cx-80*s, cy-45*s, fill="#8D6E63", width=3*s)
    c.create_line(cx-55*s, cy-13*s, cx-60*s, cy-45*s, fill="#8D6E63", width=3*s)

def draw_cactus(c, cx, cy, s):
    # Main body
    c.create_rectangle(cx-18*s, cy-70*s, cx+18*s, cy+75*s, outline="#388E3C", width=5*s, fill="")
    # Left arm
    c.create_rectangle(cx-50*s, cy-20*s, cx-18*s, cy+5*s, outline="#388E3C", width=5*s, fill="")
    c.create_rectangle(cx-50*s, cy-45*s, cx-33*s, cy-20*s, outline="#388E3C", width=5*s, fill="")
    # Right arm
    c.create_rectangle(cx+18*s, cy,      cx+50*s, cy+25*s, outline="#388E3C", width=5*s, fill="")
    c.create_rectangle(cx+33*s, cy-25*s, cx+50*s, cy,      outline="#388E3C", width=5*s, fill="")
    # Flower on top
    c.create_oval(cx-12*s, cy-85*s, cx+12*s, cy-65*s, outline="#FF80AB", width=4*s, fill="")

DRAW_FUNCTIONS = {
    # Level 1
    "Circle":       draw_circle,
    "Square":       draw_square,
    "Triangle":     draw_triangle,
    "Line":         draw_line,
    "Rectangle":    draw_rectangle,
    "Diamond":      draw_diamond,
    "Star":         draw_star,
    "Cross":        draw_cross,
    # Level 2
    "Smiley Face":  draw_smiley,
    "Sun":          draw_sun,
    "House":        draw_house,
    "Heart":        draw_heart,
    "Cloud":        draw_cloud,
    "Flower":       draw_flower,
    "Moon":         draw_moon,
    "Balloon":      draw_balloon,
    # Level 3
    "Fish":         draw_fish,
    "Tree":         draw_tree,
    "Car":          draw_car,
    "Boat":         draw_boat,
    "Bird":         draw_bird,
    "Butterfly":    draw_butterfly,
    "Snail":        draw_snail,
    "Cactus":       draw_cactus,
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

# Ordered progression — goes through drawings IN ORDER easiest → hardest
_drawing_index = 0
_last_level = 1

def _next_drawing():
    """Step forward through the ordered list; reset when level changes or list ends."""
    global _drawing_index, _last_level
    level_drawings = LEVELS[current_level]
    # Reset to start when level changes
    if current_level != _last_level:
        _drawing_index = 0
        _last_level = current_level
    # Get current then advance (loop back after last)
    drawing = level_drawings[_drawing_index % len(level_drawings)]
    _drawing_index += 1
    return drawing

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
    global current_drawing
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
    global current_level, _drawing_index, _last_level
    current_level = lvl
    _drawing_index = 0       # restart from easiest when switching level
    _last_level = lvl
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

# Eraser button — just paints white (same as canvas background)
def use_eraser():
    brush_color.set("white")
    brush_size.set(18)   # bigger size = more natural eraser feel

eraser_btn = tk.Button(
    brush_frame,
    text="🧹 Eraser",
    font=("Comic Sans MS", 13, "bold"),
    bg="#BDBDBD", fg="black",
    padx=10, pady=2,
    relief="raised", bd=3,
    command=use_eraser
)
eraser_btn.pack(side="left", padx=8)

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
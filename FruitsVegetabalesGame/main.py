import tkinter as tk
import random
import os
import sys
from PIL import Image, ImageTk

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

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
# TEXT TO SPEECH
# -------------------------

# Encouraging phrases the robot says on correct answer
CORRECT_PHRASES = [
    "Amazing! That is a {name}! Well done!",
    "Fantastic! You found the {name}! Keep it up!",
    "Excellent! It is a {name}! You are so smart!",
    "Great job! That is a {name}! Wonderful!",
    "Superb! It is a {name}! You are a champion!",
    "Brilliant! The answer is {name}! I am proud of you!",
    "Wonderful! That is a {name}! You are amazing!",
]

# Encouraging phrases on wrong answer
WRONG_PHRASES = [
    "Oops! Try again, you can do it!",
    "Not quite! Give it another try!",
    "Almost! Try once more, I believe in you!",
    "Keep trying! You are doing great!",
    "Don't give up! Try again!",
]

# -------------------------
# PATHS
# -------------------------

# BASE_PATH is the folder where this script lives
BASE_PATH = os.path.dirname(__file__)
FRUITS_PATH = os.path.join(BASE_PATH, "Fruits")
VEGETABLES_PATH = os.path.join(BASE_PATH, "Vegteabales")  # matches your folder name on disk

SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")

# Build a combined dict: item_name -> { "path": ..., "category": "Fruit"/"Vegetable" }
item_images = {}

for file in os.listdir(FRUITS_PATH):
    if file.lower().endswith(SUPPORTED_EXTENSIONS):
        name = os.path.splitext(file)[0].lower()
        item_images[name] = {
            "path": os.path.join(FRUITS_PATH, file),
            "category": "Fruit"
        }

for file in os.listdir(VEGETABLES_PATH):
    if file.lower().endswith(SUPPORTED_EXTENSIONS):
        name = os.path.splitext(file)[0].lower()
        item_images[name] = {
            "path": os.path.join(VEGETABLES_PATH, file),
            "category": "Vegetable"
        }

all_items = list(item_images.keys())

if len(all_items) < 3:
    raise RuntimeError("Need at least 3 items in Fruits + Vegetables folders.")

# -------------------------
# GAME VARIABLES
# -------------------------

score = 0
correct_item = ""

# Keep photo references alive to prevent garbage collection
photo_refs = []

# -------------------------
# NEW QUESTION
# -------------------------

def new_question():
    global correct_item, photo_refs

    # Clear old photo references
    photo_refs = []

    correct_item = random.choice(all_items)
    category = item_images[correct_item]["category"]

    question_label.config(text=f"Which one is the {correct_item.capitalize()}?")
    feedback_label.config(text="")

    speak(f"Can you find the {correct_item}?")

    # Pick 3 options including the correct one
    options = random.sample(all_items, 3)
    if correct_item not in options:
        options[0] = correct_item
    random.shuffle(options)

    for i in range(3):
        item = options[i]
        img_path = item_images[item]["path"]

        img = Image.open(img_path)
        img = img.resize((200, 200))
        photo = ImageTk.PhotoImage(img)

        photo_refs.append(photo)

        buttons[i].config(
            image=photo,
            #text=item.capitalize(),
            compound="top",
            command=lambda a=item: check_answer(a)
        )
        buttons[i].image = photo

# -------------------------
# REPEAT QUESTION
# -------------------------

def repeat_question():
    if correct_item:
        speak(f"Can you find the {correct_item}?")

# -------------------------
# CHECK ANSWER
# -------------------------

def check_answer(item):
    global score

    if item == correct_item:
        score += 1
        phrase = random.choice(CORRECT_PHRASES).format(name=item.capitalize())
        feedback_label.config(
            text=f"✔ Yes! It is a {item.capitalize()}!",
            fg="green"
        )
        speak(phrase)
    else:
        phrase = random.choice(WRONG_PHRASES)
        feedback_label.config(text=f"✖ {phrase}", fg="red")
        speak(phrase)

    score_label.config(text=f"Score: {score}")
    root.after(4500, new_question)

# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("Fruits & Vegetables Game")
root.attributes("-fullscreen", True)
root.configure(bg="#FFFDE7")
root.bind("<Escape>", lambda e: root.destroy())
start_background_music(MAIN_MUSIC_PATH, volume=0.4)

# -------------------------
# TOP BAR
# -------------------------

top_frame = tk.Frame(root, bg="#FFFDE7")
top_frame.pack(fill="x", pady=10)

score_label = tk.Label(
    top_frame,
    text="Score: 0",
    font=("Comic Sans MS", 24, "bold"),
    bg="#FFFDE7",
    fg="#388E3C"
)
score_label.pack(side="left", padx=20)

title_label = tk.Label(
    top_frame,
    text="🍎 Fruits & Vegetables 🥦",
    font=("Comic Sans MS", 26, "bold"),
    bg="#FFFDE7",
    fg="#E65100"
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

exit_button = tk.Button(
    top_frame,
    text="EXIT",
    font=("Comic Sans MS", 16, "bold"),
    bg="red",
    fg="white",
    command=root.destroy
)
exit_button.pack(side="right", padx=20)

# -------------------------
# QUESTION LABEL
# -------------------------

question_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 36, "bold"),
    bg="#FFFDE7",
    fg="#1A237E"
)
question_label.pack(pady=20)

# -------------------------
# 🔊 REPEAT BUTTON
# -------------------------

repeat_button = tk.Button(
    root,
    text="🔊 Repeat Question",
    font=("Comic Sans MS", 18, "bold"),
    bg="#4CAF50",
    fg="white",
    padx=20,
    pady=8,
    command=repeat_question
)
repeat_button.pack(pady=8)

# -------------------------
# ANSWER BUTTONS
# -------------------------

buttons_frame = tk.Frame(root, bg="#FFFDE7")
buttons_frame.pack(pady=20)

buttons = []

for i in range(3):
    btn = tk.Button(
        buttons_frame,
        width=220,
        height=220,
        font=("Comic Sans MS", 18, "bold"),
        bg="#FFF9C4",
        activebackground="#FFD54F",
        relief="raised",
        bd=4
    )
    btn.grid(row=0, column=i, padx=30)
    buttons.append(btn)

# -------------------------
# FEEDBACK LABEL
# -------------------------

feedback_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 28, "bold"),
    bg="#FFFDE7"
)
feedback_label.pack(pady=20)

# -------------------------
# START
# -------------------------

new_question()
root.mainloop()
import tkinter as tk
import random
import os
import sys
from PIL import Image, ImageTk

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
MAIN_MUSIC_PATH = resolve_existing_file(
    ROOT_DIR,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
) or os.path.join(
    ROOT_DIR,
    "Beethoven, Chopin, Liszt_ Piano Music for Deep Work, Focus Mode, & Concentration.mp3",
)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from audio_controller import create_music_controls, start_background_music, resolve_existing_file
from robot_voice import speak

CORRECT_PHRASES = [
    "Amazing! That is {name}! Well done!",
    "Fantastic! You found {name}! Keep it up!",
    "Excellent! It is {name}! You are so smart!",
    "Great job! That is {name}! Wonderful!",
    "Superb! It is {name}! You are a champion!",
    "Brilliant! The answer is {name}! I am proud of you!",
    "Wonderful! That is {name}! You are amazing!",
]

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

# Base path is the folder containing this script (avoid double-nesting)
BASE_PATH = os.path.dirname(__file__)

SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")

# Build dict: emotion_name -> list of image paths
emotion_images = {}
for folder_name in os.listdir(BASE_PATH):
    folder_path = os.path.join(BASE_PATH, folder_name)
    if os.path.isdir(folder_path):
        images = [
            os.path.join(folder_path, f)
            for f in os.listdir(folder_path)
            if f.lower().endswith(SUPPORTED_EXTENSIONS)
        ]
        if images:
            emotion_images[folder_name.lower()] = images

emotions = list(emotion_images.keys())

if len(emotions) < 3:
    raise RuntimeError("Need at least 3 emotion folders in EmotionGame.")

# -------------------------
# GAME VARIABLES
# -------------------------

score = 0
correct_emotion = ""

# Shuffle deck — every emotion appears once before repeating
_deck = []

def _next_emotion():
    global _deck
    if not _deck:
        _deck = emotions[:]
        random.shuffle(_deck)
    return _deck.pop()

# -------------------------
# HELPERS
# -------------------------

def set_buttons_state(state):
    for btn in buttons:
        btn.config(state=state)

# -------------------------
# NEW QUESTION
# -------------------------

def new_question():
    global correct_emotion

    correct_emotion = _next_emotion()

    # Pick a random image from the correct emotion's folder
    img_path = random.choice(emotion_images[correct_emotion])
    img = Image.open(img_path)
    img = img.resize((300, 300))
    photo = ImageTk.PhotoImage(img)
    image_label.config(image=photo)
    image_label.image = photo  # keep reference

    question_label.config(text="What emotion is this?")
    feedback_label.config(text="")

    speak(f"What emotion is this?")

    # Pick 3 options including correct
    options = random.sample(emotions, 3)
    if correct_emotion not in options:
        options[0] = correct_emotion
    random.shuffle(options)

    for i in range(3):
        emo = options[i]
        buttons[i].config(
            text=emo.capitalize(),
            command=lambda e=emo: check_answer(e)
        )

# -------------------------
# REPEAT QUESTION
# -------------------------

def repeat_question():
    if correct_emotion:
        speak("What emotion is this?")

# -------------------------
# CHECK ANSWER
# -------------------------

def check_answer(emotion):
    global score

    if emotion == correct_emotion:
        set_buttons_state("disabled")
        score += 1
        phrase = random.choice(CORRECT_PHRASES).format(name=emotion.capitalize())
        feedback_label.config(
            text=f"✔ Yes! It is {emotion.capitalize()}!",
            fg="green"
        )
        speak(phrase)
        score_label.config(text=f"Score: {score}")
        root.after(4500, lambda: [set_buttons_state("normal"), new_question()])
    else:
        phrase = random.choice(WRONG_PHRASES)
        feedback_label.config(text=f"✖ {phrase}", fg="red")
        speak(phrase)
        # Keep same image and same buttons — child tries again

# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("Emotion Game")
root.attributes("-fullscreen", True)
root.configure(bg="#F3E5F5")
root.bind("<Escape>", lambda e: root.destroy())
start_background_music(MAIN_MUSIC_PATH, volume=0.4)

# -------------------------
# TOP BAR
# -------------------------

top_frame = tk.Frame(root, bg="#F3E5F5")
top_frame.pack(fill="x", pady=10)

score_label = tk.Label(
    top_frame,
    text="Score: 0",
    font=("Comic Sans MS", 24, "bold"),
    bg="#F3E5F5",
    fg="#6A1B9A"
)
score_label.pack(side="left", padx=20)

title_label = tk.Label(
    top_frame,
    text="😊 Emotion Game 😢",
    font=("Comic Sans MS", 26, "bold"),
    bg="#F3E5F5",
    fg="#E65100"
)
title_label.pack(side="left", expand=True)

music_panel = tk.Frame(root, bg="#F3E5F5")
music_controls = create_music_controls(music_panel, bg="#F3E5F5", fg="#6A1B9A")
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
    bg="#F3E5F5",
    fg="#1A237E"
)
question_label.pack(pady=10)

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
repeat_button.pack(pady=6)

# -------------------------
# IMAGE DISPLAY
# -------------------------

image_label = tk.Label(root, bg="#F3E5F5", relief="flat")
image_label.pack(pady=10)

# -------------------------
# ANSWER BUTTONS
# -------------------------

buttons_frame = tk.Frame(root, bg="#F3E5F5")
buttons_frame.pack(pady=15)

buttons = []

for i in range(3):
    btn = tk.Button(
        buttons_frame,
        width=14,
        height=3,
        font=("Comic Sans MS", 22, "bold"),
        bg="#EDE7F6",
        activebackground="#CE93D8",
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
    bg="#F3E5F5"
)
feedback_label.pack(pady=15)

# -------------------------
# START
# -------------------------

new_question()
root.mainloop()
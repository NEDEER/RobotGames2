import tkinter as tk
import random
import os
import sys
from PIL import Image, ImageTk
import pygame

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
# INIT SOUND
# -------------------------

pygame.mixer.init()

# -------------------------
# PATHS
# -------------------------

BASE_PATH = os.path.dirname(__file__)
IMAGE_PATH = os.path.join(BASE_PATH, "images")
SOUND_PATH = os.path.join(BASE_PATH, "Sounds")

# Supported image extensions
SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")

# Build a dict: animal_name -> full image path (handles any extension)
animal_images = {}
for file in os.listdir(IMAGE_PATH):
    if file.lower().endswith(SUPPORTED_EXTENSIONS):
        name = os.path.splitext(file)[0].lower()
        animal_images[name] = os.path.join(IMAGE_PATH, file)

animals = list(animal_images.keys())

if len(animals) < 3:
    raise RuntimeError("Need at least 3 animals in the images folder.")

# -------------------------
# GAME VARIABLES
# -------------------------

score = 0
correct_animal = ""

# Keep photo references alive to prevent garbage collection
photo_refs = []

# -------------------------
# PLAY SOUND
# -------------------------

def play_sound(animal):
    folder = os.path.join(SOUND_PATH, animal)
    if not os.path.isdir(folder):
        print(f"[WARNING] No sound folder for: {animal}")
        return
    sounds = os.listdir(folder)
    if not sounds:
        print(f"[WARNING] No sounds in folder: {folder}")
        return

    # Shuffle so we try different files on bad formats
    random.shuffle(sounds)

    for sound_file in sounds:
        sound_path = os.path.join(folder, sound_file)
        try:
            # Try music loader first (supports mp3, ogg, wav)
            pygame.mixer.music.load(sound_path)
            pygame.mixer.music.play()
            return
        except pygame.error:
            try:
                # Fallback: try Sound object (PCM wav)
                snd = pygame.mixer.Sound(sound_path)
                snd.play()
                return
            except pygame.error as e:
                print(f"[WARNING] Skipping unsupported file {sound_file}: {e}")
                continue

    print(f"[ERROR] No playable sound found for: {animal}")

# -------------------------
# NEW QUESTION
# -------------------------

def new_question():
    global correct_animal, photo_refs

    # Clear old photo references before loading new ones
    photo_refs = []

    correct_animal = random.choice(animals)

    question_label.config(text="Which animal makes this sound?")
    feedback_label.config(text="")

    # Delay TTS so it does not interrupt previous "Correct! It is a ..." speech
    root.after(1500, lambda: speak("Listen carefully"))
    root.after(2500, lambda: play_sound(correct_animal))

    options = random.sample(animals, 3)
    if correct_animal not in options:
        options[0] = correct_animal
    random.shuffle(options)

    for i in range(3):
        animal = options[i]

        # ✅ FIX: use the pre-built dict to get the correct path + extension
        img_path = animal_images[animal]

        img = Image.open(img_path)
        img = img.resize((200, 200))
        photo = ImageTk.PhotoImage(img)

        # ✅ FIX: keep a reference in the list so it won't be garbage collected
        photo_refs.append(photo)

        buttons[i].config(
            image=photo,
            text=animal.capitalize(),
            compound="top",
            command=lambda a=animal: check_answer(a)
        )
        # Also store on button itself as a backup
        buttons[i].image = photo

# -------------------------
# REPLAY SOUND
# -------------------------

def replay_sound():
    if correct_animal:
        play_sound(correct_animal)

# -------------------------
# CHECK ANSWER
# -------------------------

def check_answer(animal):
    global score

    if animal == correct_animal:
        score += 1
        feedback_label.config(text=f"✔ Correct! It's a {animal.capitalize()}!", fg="green")
        speak(f"Correct! It is a {animal}!")
    else:
        feedback_label.config(text="✖ Try again", fg="red")
        speak("Try again")

    score_label.config(text=f"Score: {score}")
    # 3 seconds gives TTS enough time to finish saying the animal name
    root.after(3000, new_question)

# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("Animal Sound Game")
root.attributes("-fullscreen", True)
root.bind("<Escape>", lambda e: root.destroy())
start_background_music(MAIN_MUSIC_PATH, volume=0.4)

# -------------------------
# TOP BAR
# -------------------------

top_frame = tk.Frame(root)
top_frame.pack(fill="x", pady=10)

score_label = tk.Label(
    top_frame,
    text="Score: 0",
    font=("Comic Sans MS", 24, "bold")
)
score_label.pack(side="left", padx=20)

music_panel = tk.Frame(root)
music_controls = create_music_controls(music_panel)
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
music_btn.pack(side="right", padx=10)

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
# QUESTION
# -------------------------

question_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 40, "bold")
)
question_label.pack(pady=20)

# -------------------------
# 🔊 REPLAY BUTTON
# -------------------------

replay_button = tk.Button(
    root,
    text="🔊 Replay Sound",
    font=("Comic Sans MS", 18, "bold"),
    bg="#4CAF50",
    fg="white",
    padx=20,
    pady=10,
    command=replay_sound
)
replay_button.pack(pady=10)

# -------------------------
# BUTTONS
# -------------------------

buttons_frame = tk.Frame(root)
buttons_frame.pack(pady=20)

buttons = []

for i in range(3):
    btn = tk.Button(
        buttons_frame,
        width=220,
        height=220,
        font=("Comic Sans MS", 18, "bold")
    )
    btn.grid(row=0, column=i, padx=30)
    buttons.append(btn)

# -------------------------
# FEEDBACK
# -------------------------

feedback_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 30, "bold")
)
feedback_label.pack(pady=30)

# -------------------------
# START
# -------------------------

new_question()
root.mainloop()
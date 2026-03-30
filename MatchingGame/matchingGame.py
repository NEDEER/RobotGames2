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

CORRECT_PHRASES = [
    "Amazing! You found a match! Well done!",
    "Fantastic! Great memory! Keep it up!",
    "Excellent! You are so smart!",
    "Great job! You found it! Wonderful!",
    "Superb! You are a champion!",
    "Brilliant! I am proud of you!",
    "Wonderful! You are amazing!",
]

WRONG_PHRASES = [
    "Oops! Try again, you can do it!",
    "Not quite! Give it another try!",
    "Almost! Try once more, I believe in you!",
    "Keep trying! You are doing great!",
    "Don't give up! Try again!",
]

WIN_PHRASES = [
    "You found all the matches! You are incredible!",
    "Amazing! You won the game! You are a superstar!",
    "Brilliant! You matched them all! Well done!",
    "Fantastic! You cleared the board! You are a champion!",
]

# -------------------------
# PATHS
# -------------------------

BASE_PATH = os.path.dirname(__file__)
SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp")

# Load all categories (subfolders)
categories = {}
for folder in os.listdir(BASE_PATH):
    folder_path = os.path.join(BASE_PATH, folder)
    if os.path.isdir(folder_path):
        images = {}
        for file in os.listdir(folder_path):
            if file.lower().endswith(SUPPORTED_EXTENSIONS):
                name = os.path.splitext(file)[0].lower()
                images[name] = os.path.join(folder_path, file)
        if len(images) >= 3:
            categories[folder] = images

if not categories:
    raise RuntimeError("No valid category folders found in MatchingGame/")

# -------------------------
# CARD SIZE & LAYOUT
# -------------------------

CARD_W = 180
CARD_H = 180
COLS = 3
ROWS = 2
TOTAL_CARDS = COLS * ROWS  # 6 cards = 3 pairs

# Card back color
CARD_BACK_COLOR = "#5C6BC0"
CARD_BACK_HOVER  = "#7986CB"

# -------------------------
# GAME STATE
# -------------------------

score          = 0
current_category = ""
card_items     = []   # list of 6 names (3 pairs, shuffled)
card_images    = {}   # name -> PhotoImage
card_flipped   = []   # bool per card index
card_matched   = []   # bool per card index
first_pick     = None # index of first flipped card
waiting        = False  # locked while showing mismatch
photo_refs     = []

# -------------------------
# CARD BACK IMAGE (drawn with canvas)
# -------------------------

def make_back_photo():
    from PIL import Image as PILImage, ImageDraw
    img = PILImage.new("RGB", (CARD_W, CARD_H), color="#5C6BC0")
    draw = ImageDraw.Draw(img)
    # Simple pattern: question mark style dots
    for y in range(10, CARD_H, 30):
        for x in range(10, CARD_W, 30):
            draw.ellipse([x, y, x+14, y+14], fill="#7986CB")
    return ImageTk.PhotoImage(img)

# -------------------------
# BUILD BOARD
# -------------------------

def new_game():
    global current_category, card_items, card_images, card_flipped
    global card_matched, first_pick, waiting, photo_refs, back_photo

    first_pick  = None
    waiting     = False
    card_flipped = [False] * TOTAL_CARDS
    card_matched = [False] * TOTAL_CARDS
    photo_refs   = []

    # Pick a random category
    current_category = random.choice(list(categories.keys()))
    images = categories[current_category]

    # Pick 3 random items from category
    chosen = random.sample(list(images.keys()), 3)

    # Duplicate to make pairs, then shuffle
    card_items = chosen * 2
    random.shuffle(card_items)

    # Pre-load images
    card_images = {}
    for name in chosen:
        img_path = images[name]
        img = Image.open(img_path).resize((CARD_W, CARD_H))
        photo = ImageTk.PhotoImage(img)
        card_images[name] = photo
        photo_refs.append(photo)

    back_photo = make_back_photo()
    photo_refs.append(back_photo)

    # Update category label
    category_label.config(text=f"Category: {current_category.capitalize()}")
    feedback_label.config(text="")
    score_label.config(text=f"Score: {score}")

    # Draw all cards face-down
    for i, btn in enumerate(card_buttons):
        btn.config(
            image=back_photo,
            bg=CARD_BACK_COLOR,
            activebackground=CARD_BACK_HOVER,
            state="normal",
            relief="raised"
        )
        btn.image = back_photo

    speak(f"Find the matching pairs! Category is {current_category}!")

# -------------------------
# FLIP CARD
# -------------------------

def flip_card(index):
    global first_pick, waiting

    if waiting:
        return
    if card_flipped[index] or card_matched[index]:
        return

    # Flip this card
    card_flipped[index] = True
    name = card_items[index]
    card_buttons[index].config(
        image=card_images[name],
        bg="#FFF9C4",
        relief="sunken"
    )
    card_buttons[index].image = card_images[name]

    if first_pick is None:
        # First card of the pair
        first_pick = index
    else:
        # Second card — check for match
        second_pick = index
        name1 = card_items[first_pick]
        name2 = card_items[second_pick]

        if name1 == name2:
            # MATCH!
            card_matched[first_pick] = True
            card_matched[second_pick] = True
            # Green highlight on matched cards
            card_buttons[first_pick].config(bg="#A5D6A7", relief="flat")
            card_buttons[second_pick].config(bg="#A5D6A7", relief="flat")
            phrase = random.choice(CORRECT_PHRASES)
            feedback_label.config(text=f"✔ {phrase}", fg="green")
            speak(phrase)
            score_label.config(text=f"Score: {score}")
            first_pick = None

            # Check if all matched
            if all(card_matched):
                root.after(1500, handle_win)
        else:
            # NO MATCH — lock board, flip back after delay
            waiting = True
            phrase = random.choice(WRONG_PHRASES)
            feedback_label.config(text=f"✖ {phrase}", fg="red")
            speak(phrase)
            saved_first = first_pick
            first_pick = None
            root.after(1500, lambda: flip_back(saved_first, second_pick))

# -------------------------
# FLIP BACK (no match)
# -------------------------

def flip_back(i1, i2):
    global waiting
    card_flipped[i1] = False
    card_flipped[i2] = False
    for idx in [i1, i2]:
        card_buttons[idx].config(
            image=back_photo,
            bg=CARD_BACK_COLOR,
            activebackground=CARD_BACK_HOVER,
            relief="raised"
        )
        card_buttons[idx].image = back_photo
    waiting = False

# -------------------------
# WIN
# -------------------------

def handle_win():
    global score
    score += 1
    score_label.config(text=f"Score: {score}")
    phrase = random.choice(WIN_PHRASES)
    feedback_label.config(text="🎉 You matched them all!", fg="#E65100")
    speak(phrase)
    root.after(4000, new_game)

# -------------------------
# GUI
# -------------------------

root = tk.Tk()
root.title("Matching Game")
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
    text="🃏 Matching Game 🃏",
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
# CATEGORY LABEL
# -------------------------

category_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 28, "bold"),
    bg="#FFFDE7",
    fg="#1A237E"
)
category_label.pack(pady=10)

# -------------------------
# REPLAY BUTTON
# -------------------------

replay_button = tk.Button(
    root,
    text="🔊 Repeat",
    font=("Comic Sans MS", 18, "bold"),
    bg="#4CAF50",
    fg="white",
    padx=20,
    pady=8,
    command=lambda: speak(f"Find the matching pairs! Category is {current_category}!")
)
replay_button.pack(pady=5)

# -------------------------
# CARD GRID
# -------------------------

cards_frame = tk.Frame(root, bg="#FFFDE7")
cards_frame.pack(pady=20)

card_buttons = []

for i in range(TOTAL_CARDS):
    row = i // COLS
    col = i % COLS
    btn = tk.Button(
        cards_frame,
        width=CARD_W,
        height=CARD_H,
        bg=CARD_BACK_COLOR,
        activebackground=CARD_BACK_HOVER,
        relief="raised",
        bd=4,
        command=lambda idx=i: flip_card(idx)
    )
    btn.grid(row=row, column=col, padx=20, pady=15)
    card_buttons.append(btn)

# -------------------------
# FEEDBACK
# -------------------------

feedback_label = tk.Label(
    root,
    text="",
    font=("Comic Sans MS", 28, "bold"),
    bg="#FFFDE7"
)
feedback_label.pack(pady=15)

# -------------------------
# START
# -------------------------

new_game()
root.mainloop()
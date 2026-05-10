import tkinter as tk
import random
import math
import time
import os

root = tk.Tk()
root.title("Whack-A-Dot: Two-Dot Mode")
root.geometry("500x700")

CAN_W = 460
CAN_H = 400
DOT_R = 15
INITIAL_SPEED = 1000
MIN_SPEED = 300
SPEED_STEP = 50
GAME_DURATION = 30
COLORS = ["red", "blue", "green", "orange", "purple", "hot pink", "cyan", "gold"]
HS_FILE = "highscore.txt"

score = 0
misses = 0
time_left = GAME_DURATION
current_speed = INITIAL_SPEED
game_running = True
combo_count = 0
last_hit_time = 0

dots = {
    "normal": {"x": 0, "y": 0, "id": None, "color": "red", "points": 1},
    "bonus": {"x": 0, "y": 0, "id": None, "color": "gold", "points": 3}
}

def load_high_score():
    if os.path.exists(HS_FILE):
        with open(HS_FILE, "r") as f:
            try:
                return int(f.read())
            except:
                return 0
    return 0

def save_high_score(new_hs):
    with open(HS_FILE, "w") as f:
        f.write(str(new_hs))

high_score = load_high_score()

canvas = tk.Canvas(root, bg="white", width=CAN_W, height=CAN_H)
canvas.pack(padx=10, pady=10)

info_label = tk.Label(root, text="", font=("Arial", 12))
info_label.pack(pady=4)

hs_label = tk.Label(root, text=f"Best: {high_score}", font=("Arial", 10, "italic"), fg="gray")
hs_label.pack()

combo_label = tk.Label(root, text="", font=("Arial", 16, "bold"), fg="dark orange")
combo_label.pack()

def update_countdown():
    global time_left, game_running, countdown_id, high_score
    if time_left > 0:
        time_left -= 1
        update_ui()
        countdown_id = root.after(1000, update_countdown)
    else:
        game_running = False
        canvas.delete("all")
        if score > high_score:
            high_score = score
            save_high_score(high_score)
            info_label.config(text=f"NEW RECORD! Score: {score}", fg="green")
        else:
            info_label.config(text=f"GAME OVER! Score: {score}", fg="red")

def update_ui():
    info_label.config(text=f"Time: {time_left} | Hits: {score} | Misses: {misses}")

def move_dot(dot_type):
    global timer_id
    if not game_running: return

    d = dots[dot_type]

    if d["id"]:
        canvas.delete(d["id"])

    d["x"] = random.randint(DOT_R, CAN_W - DOT_R)
    d["y"] = random.randint(DOT_R, CAN_H - DOT_R)

    if dot_type == "normal":
        d["color"] = random.choice(COLORS)
    else:
        d["color"] = "gold"

    d["id"] = canvas.create_oval(
        d["x"] - DOT_R, d["y"] - DOT_R, d["x"] + DOT_R, d["y"] + DOT_R,
        fill=d["color"],
        outline="black" if dot_type == "bonus" else ""
    )


def auto_jump():
    global timer_id
    if not game_running: return

    move_dot("normal")
    move_dot("bonus")

    timer_id = root.after(current_speed, auto_jump)

def on_click(event):
    global score, misses, current_speed, combo_count, last_hit_time
    if not game_running: return

    hit_detected = False

    for dot_type, d in dots.items():
        dist = math.hypot(event.x - d["x"], event.y - d["y"])
        if dist <= DOT_R:

            now = time.time()
            if now - last_hit_time <= 1.0:
                combo_count += 1
            else:
                combo_count = 1

            last_hit_time = now
            score += d["points"]

            if combo_count == 3:
                score += 2
                show_combo_feedback()
                combo_count = 0

            current_speed = max(MIN_SPEED, current_speed - SPEED_STEP)
            move_dot(dot_type)
            hit_detected = True
            break

    if not hit_detected:
        misses += 1
        combo_count = 0
        combo_label.config(text="")

    update_ui()

def show_combo_feedback():
    combo_label.config(text="🔥 3-HIT COMBO! +2 PTS 🔥")
    root.after(800, lambda: combo_label.config(text=""))

def reset_game():
    global score, misses, current_speed, time_left, game_running, combo_count, last_hit_time
    if 'countdown_id' in globals(): root.after_cancel(countdown_id)
    if 'timer_id' in globals(): root.after_cancel(timer_id)

    score, misses, combo_count = 0, 0, 0
    last_hit_time = 0
    time_left, current_speed = GAME_DURATION, INITIAL_SPEED
    game_running = True

    info_label.config(fg="black")
    hs_label.config(text=f"Best: {high_score}")
    update_ui()
    auto_jump()
    update_countdown()

canvas.bind("<Button-1>", on_click)
reset_btn = tk.Button(root, text="Reset / Start Game", command=reset_game)
reset_btn.pack(pady=5)

reset_game()
root.mainloop()
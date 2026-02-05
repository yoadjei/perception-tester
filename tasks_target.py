# target hitting task - start button, target spawn, timer, ease rating

import tkinter as tk
from tkinter import messagebox
import math
import random
from typing import Callable, Optional, List

from trial_plan import TargetTrial, generate_target_trials
from visual_controls import compute_theme, apply_theme_to_widget, apply_theme_to_canvas
from session_state import session
from logger_csv import get_logger


class TargetHittingTask:
    def __init__(self, parent_frame: tk.Frame, get_theme: Callable):
        self.parent = parent_frame
        self.get_theme = get_theme
        
        self.trials: List[TargetTrial] = []
        self.current_trial_index = 0
        self.running = False
        self.awaiting_start = False
        self.current_trial: Optional[TargetTrial] = None
        
        # callbacks
        self.on_settings_needed: Optional[Callable] = None
        self.on_all_complete: Optional[Callable] = None
        
        self._build_ui()
    
    def _build_ui(self):
        # instruction
        self.instruction = tk.Label(self.parent, 
                                    text="Click Start, then click the target as fast as you can.")
        self.instruction.pack(pady=10)
        
        # canvas for start button and target
        self.canvas = tk.Canvas(self.parent, width=500, height=400)
        self.canvas.pack(pady=10)
        self.canvas.bind("<Button-1>", self._on_canvas_click)
        
        # start trials button
        self.start_btn = tk.Button(self.parent, text="Start Trials", command=self.start_trials)
        self.start_btn.pack(pady=10)
        
        # progress
        self.progress_var = tk.StringVar(value="")
        self.progress_label = tk.Label(self.parent, textvariable=self.progress_var)
        self.progress_label.pack(pady=5)
        
        # canvas center
        self.cx = 250
        self.cy = 200
        
        # target position and size
        self.target_x = 0
        self.target_y = 0
        self.target_size = 0
    
    def start_trials(self):
        if not session.participant_id:
            messagebox.showwarning("Warning", "Enter participant ID first")
            return
        
        self.trials = generate_target_trials()
        self.current_trial_index = 0
        self.running = True
        self.start_btn.configure(state=tk.DISABLED)
        self._setup_trial()
    
    def _setup_trial(self):
        if self.current_trial_index >= len(self.trials):
            self._finish_all()
            return
        
        trial = self.trials[self.current_trial_index]
        self.current_trial = trial
        
        # update visual settings
        if self.on_settings_needed:
            self.on_settings_needed(trial.contrast, "Medium", trial.brightness)
        
        session.set_visual_settings(trial.contrast, "Medium", trial.brightness)
        
        # update progress
        self.progress_var.set(f"Trial {self.current_trial_index + 1} of {len(self.trials)}")
        
        # apply theme
        self.apply_theme()
        
        # show start button
        self._draw_start_button()
        self.awaiting_start = True
    
    def _draw_start_button(self):
        self.canvas.delete("all")
        theme = self.get_theme()
        
        # start button at center - use green for visibility
        size = 40
        x1, y1 = self.cx - size, self.cy - size
        x2, y2 = self.cx + size, self.cy + size
        
        self.canvas.create_oval(x1, y1, x2, y2, fill="#4CAF50",
                               outline=theme.outline_color, width=3, tags="start")
        self.canvas.create_text(self.cx, self.cy, text="START",
                               fill="white", font=("Helvetica", 12, "bold"), tags="start")
        self.canvas.update()
    
    def _spawn_target(self):
        self.canvas.delete("all")
        theme = self.get_theme()
        trial = self.current_trial
        
        # target size from trial plan
        self.target_size = trial.size_px
        half = self.target_size / 2
        
        # canvas bounds with padding for target size
        min_x = half + 10
        max_x = 500 - half - 10
        min_y = half + 10
        max_y = 400 - half - 10
        
        # try random angles until we find one that keeps target in bounds
        for _ in range(20):
            angle = random.uniform(0, 2 * math.pi)
            tx = self.cx + trial.distance_px * math.cos(angle)
            ty = self.cy + trial.distance_px * math.sin(angle)
            if min_x <= tx <= max_x and min_y <= ty <= max_y:
                break
        else:
            # fallback: place at reduced distance within bounds
            angle = random.uniform(0, 2 * math.pi)
            max_dist = min(max_x - self.cx, self.cx - min_x, max_y - self.cy, self.cy - min_y)
            dist = min(trial.distance_px, max_dist - 10)
            tx = self.cx + dist * math.cos(angle)
            ty = self.cy + dist * math.sin(angle)
        
        self.target_x = tx
        self.target_y = ty
        
        # draw target - red for visibility
        x1 = self.target_x - half
        y1 = self.target_y - half
        x2 = self.target_x + half
        y2 = self.target_y + half
        
        self.canvas.create_oval(x1, y1, x2, y2, fill="#F44336",
                               outline=theme.outline_color, width=2, tags="target")
        self.canvas.update()
        
        # start timer
        session.start_trial()
        self.awaiting_start = False
    
    def _on_canvas_click(self, event):
        if not self.running:
            return
        
        if self.awaiting_start:
            # check if clicked inside start button
            dx = event.x - self.cx
            dy = event.y - self.cy
            if dx*dx + dy*dy <= 40*40:
                self._spawn_target()
            return
        
        # check if clicked on target
        dx = event.x - self.target_x
        dy = event.y - self.target_y
        if dx*dx + dy*dy <= (self.target_size/2)**2:
            self._on_target_hit()
        # else ignore misclick
    
    def _on_target_hit(self):
        time_taken = session.get_trial_time_seconds()
        
        # ask ease rating
        ease = self._ask_ease_rating()
        if ease is None:
            ease = 3
        
        # log trial
        logger = get_logger()
        trial = self.current_trial
        
        logger.log_target_trial(
            participant_id=session.participant_id,
            trial_index=self.current_trial_index + 1,
            visual_condition=session.get_visual_condition_string(),
            time_taken_seconds=time_taken,
            ease_rating=ease,
            target_distance_px=trial.distance_px,
            target_size_px=trial.size_px
        )
        
        # next trial
        self.current_trial_index += 1
        session.increment_trial()
        self._setup_trial()
    
    def _ask_ease_rating(self) -> Optional[int]:
        dialog = tk.Toplevel(self.parent)
        dialog.title("Ease Rating")
        dialog.geometry("300x150")
        dialog.transient(self.parent)
        dialog.grab_set()
        
        result = [None]
        
        tk.Label(dialog, text="How easy was this task?").pack(pady=10)
        tk.Label(dialog, text="1 = very difficult, 5 = very easy").pack()
        
        btn_frame = tk.Frame(dialog)
        btn_frame.pack(pady=15)
        
        for i in range(1, 6):
            btn = tk.Button(btn_frame, text=str(i), width=4,
                           command=lambda v=i: [result.__setitem__(0, v), dialog.destroy()])
            btn.pack(side=tk.LEFT, padx=5)
        
        dialog.wait_window()
        return result[0]
    
    def _finish_all(self):
        self.running = False
        self.awaiting_start = False
        self.start_btn.configure(state=tk.NORMAL)
        self.progress_var.set("All trials complete!")
        self.canvas.delete("all")
        if self.on_all_complete:
            self.on_all_complete()
    
    def apply_theme(self):
        theme = self.get_theme()
        apply_theme_to_widget(self.instruction, theme)
        apply_theme_to_widget(self.progress_label, theme)
        apply_theme_to_canvas(self.canvas, theme)
        self.parent.configure(bg=theme.bg_color)
        apply_theme_to_widget(self.start_btn, theme, is_button=True)

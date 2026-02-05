# identification task - necker cube, response buttons, timer, ease rating

import tkinter as tk
from tkinter import messagebox
from typing import Callable, Optional, List

from trial_plan import IdentificationTrial, generate_identification_trials
from visual_controls import compute_theme, apply_theme_to_widget, apply_theme_to_canvas
from session_state import session
from logger_csv import get_logger


class IdentificationTask:
    def __init__(self, parent_frame: tk.Frame, get_theme: Callable):
        self.parent = parent_frame
        self.get_theme = get_theme
        
        self.trials: List[IdentificationTrial] = []
        self.current_trial_index = 0
        self.running = False
        
        # callbacks
        self.on_trial_complete: Optional[Callable] = None
        self.on_all_complete: Optional[Callable] = None
        self.on_settings_needed: Optional[Callable] = None
        
        self._build_ui()
    
    def _build_ui(self):
        # instruction label
        self.instruction = tk.Label(self.parent, text="Look at the shape and pick what you think it is.")
        self.instruction.pack(pady=10)
        
        # canvas for necker cube
        self.canvas = tk.Canvas(self.parent, width=400, height=300)
        self.canvas.pack(pady=10)
        
        # response buttons frame
        self.btn_frame = tk.Frame(self.parent)
        self.btn_frame.pack(pady=10)
        
        self.btn_a = tk.Button(self.btn_frame, text="Front-facing left",
                               command=lambda: self._on_response("Front-facing left"))
        self.btn_a.pack(side=tk.LEFT, padx=20)
        
        self.btn_b = tk.Button(self.btn_frame, text="Front-facing right",
                               command=lambda: self._on_response("Front-facing right"))
        self.btn_b.pack(side=tk.LEFT, padx=20)
        
        # start trials button
        self.start_btn = tk.Button(self.parent, text="Start Trials", command=self.start_trials)
        self.start_btn.pack(pady=10)
        
        # progress label
        self.progress_var = tk.StringVar(value="")
        self.progress_label = tk.Label(self.parent, textvariable=self.progress_var)
        self.progress_label.pack(pady=5)
        
        # disable response buttons until running
        self._set_response_buttons_state(False)
    
    def _set_response_buttons_state(self, enabled: bool):
        state = tk.NORMAL if enabled else tk.DISABLED
        self.btn_a.configure(state=state)
        self.btn_b.configure(state=state)
    
    def start_trials(self):
        if not session.participant_id:
            messagebox.showwarning("Warning", "Enter participant ID first")
            return
        
        self.trials = generate_identification_trials()
        self.current_trial_index = 0
        self.running = True
        self.start_btn.configure(state=tk.DISABLED)
        self._run_trial()
    
    def _run_trial(self):
        if self.current_trial_index >= len(self.trials):
            self._finish_all()
            return
        
        trial = self.trials[self.current_trial_index]
        
        # update visual settings for this trial
        if self.on_settings_needed:
            self.on_settings_needed(trial.contrast, trial.size, trial.brightness)
        
        session.set_visual_settings(trial.contrast, trial.size, trial.brightness)
        
        # update progress
        self.progress_var.set(f"Trial {self.current_trial_index + 1} of {len(self.trials)}")
        
        # apply theme and draw cube
        self.apply_theme()
        self._draw_necker_cube()
        
        # enable buttons and start timer
        self._set_response_buttons_state(True)
        session.start_trial()
    
    def _draw_necker_cube(self):
        self.canvas.delete("all")
        theme = self.get_theme()
        
        # cube dimensions scaled by theme
        scale = theme.cube_scale
        cx, cy = 200, 150  # center
        size = 80 * scale
        offset = 40 * scale
        
        # front face
        x1, y1 = cx - size/2, cy - size/2 + offset
        x2, y2 = cx + size/2, cy + size/2 + offset
        
        # back face
        x3, y3 = cx - size/2 + offset, cy - size/2
        x4, y4 = cx + size/2 + offset, cy + size/2
        
        line_width = max(2, int(2 * scale))
        color = theme.outline_color
        
        # front face
        self.canvas.create_rectangle(x1, y1, x2, y2, outline=color, width=line_width)
        
        # back face
        self.canvas.create_rectangle(x3, y3, x4, y4, outline=color, width=line_width)
        
        # connecting edges
        self.canvas.create_line(x1, y1, x3, y3, fill=color, width=line_width)
        self.canvas.create_line(x2, y1, x4, y3, fill=color, width=line_width)
        self.canvas.create_line(x1, y2, x3, y4, fill=color, width=line_width)
        self.canvas.create_line(x2, y2, x4, y4, fill=color, width=line_width)
    
    def _on_response(self, choice: str):
        if not self.running:
            return
        
        self._set_response_buttons_state(False)
        
        # get time taken
        time_taken = session.get_trial_time_seconds()
        
        # ask for ease rating
        ease = self._ask_ease_rating()
        if ease is None:
            ease = 3  # default if they cancel
        
        # log trial
        logger = get_logger()
        logger.log_identification_trial(
            participant_id=session.participant_id,
            trial_index=self.current_trial_index + 1,
            visual_condition=session.get_visual_condition_string(),
            time_taken_seconds=time_taken,
            ease_rating=ease,
            identification_choice=choice
        )
        
        # next trial
        self.current_trial_index += 1
        session.increment_trial()
        self._run_trial()
    
    def _ask_ease_rating(self) -> Optional[int]:
        # popup dialog for ease rating 1-5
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
        self.btn_frame.configure(bg=theme.bg_color)
        apply_theme_to_widget(self.btn_a, theme, is_button=True)
        apply_theme_to_widget(self.btn_b, theme, is_button=True)
        apply_theme_to_widget(self.start_btn, theme, is_button=True)
        
        # redraw cube if running
        if self.running:
            self._draw_necker_cube()

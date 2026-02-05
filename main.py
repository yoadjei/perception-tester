# main.py - entry point, builds window, wires everything together

import tkinter as tk
from tkinter import messagebox
import os
import sys

# add current dir to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ui_layout import MainLayout
from tasks_identification import IdentificationTask
from tasks_target import TargetHittingTask
from session_state import session
from logger_csv import init_logger


class App:
    def __init__(self):
        # init logger with correct path
        base_path = os.path.dirname(os.path.abspath(__file__))
        init_logger(base_path)
        
        # create main window
        self.root = tk.Tk()
        self.layout = MainLayout(self.root)
        
        # wire up callbacks
        self.layout.on_start_session = self._on_start_session
        self.layout.on_settings_change = self._on_settings_change
        
        # create task controllers
        self.identification = IdentificationTask(
            self.layout.identification_frame,
            self.layout.get_current_theme
        )
        self.identification.on_settings_needed = self._update_settings
        self.identification.on_all_complete = lambda: self.layout.set_status("Identification complete!")
        
        self.target = TargetHittingTask(
            self.layout.target_frame,
            self.layout.get_current_theme
        )
        self.target.on_settings_needed = self._update_settings
        self.target.on_all_complete = lambda: self.layout.set_status("Target Hitting complete!")
        
        # apply initial theme to tasks
        self.identification.apply_theme()
        self.target.apply_theme()
    
    def _on_start_session(self):
        pid = self.layout.participant_var.get().strip()
        if not pid:
            messagebox.showwarning("Warning", "Please enter a participant ID")
            return
        
        session.start_session(pid)
        self.layout.set_status(f"Session started for participant: {pid}")
    
    def _on_settings_change(self):
        settings = self.layout.get_settings()
        session.set_visual_settings(
            settings["contrast"],
            settings["size"],
            settings["brightness"]
        )
        # update task themes
        self.identification.apply_theme()
        self.target.apply_theme()
    
    def _update_settings(self, contrast: str, size: str, brightness: int):
        # called by tasks when they need to change settings for a trial
        self.layout.set_settings(contrast, size, brightness)
        session.set_visual_settings(contrast, size, brightness)
    
    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = App()
    app.run()

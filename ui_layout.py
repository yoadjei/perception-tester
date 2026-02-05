# ui layout - main window with left controls and right task tabs

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional

from visual_controls import compute_theme, apply_theme_to_widget


class MainLayout:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Human Perception Tester")
        self.root.geometry("900x650")
        
        # callbacks set by main.py
        self.on_start_session: Optional[Callable] = None
        self.on_settings_change: Optional[Callable] = None
        
        # current settings
        self.contrast_var = tk.StringVar(value="High")
        self.size_var = tk.StringVar(value="Medium")
        self.brightness_var = tk.IntVar(value=60)
        self.participant_var = tk.StringVar(value="")
        
        # build the layout
        self._build_left_panel()
        self._build_right_panel()
        self._build_status_bar()
        
        # store widgets that need theming
        self.themed_widgets = []
        self.themed_buttons = []
        
        # apply initial theme
        self.apply_current_theme()
    
    def _build_left_panel(self):
        # left panel frame
        self.left_frame = tk.Frame(self.root, width=220)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        self.left_frame.pack_propagate(False)
        
        # title
        self.title_label = tk.Label(self.left_frame, text="Settings", font=("Helvetica", 16, "bold"))
        self.title_label.pack(pady=(0, 15))
        
        # contrast selector
        self.contrast_label = tk.Label(self.left_frame, text="Contrast:")
        self.contrast_label.pack(anchor=tk.W)
        for val in ["High", "Medium", "Low"]:
            rb = tk.Radiobutton(self.left_frame, text=val, variable=self.contrast_var,
                               value=val, command=self._on_setting_changed)
            rb.pack(anchor=tk.W, padx=10)
        
        tk.Frame(self.left_frame, height=15).pack()
        
        # size selector
        self.size_label = tk.Label(self.left_frame, text="Size:")
        self.size_label.pack(anchor=tk.W)
        for val in ["Small", "Medium", "Large"]:
            rb = tk.Radiobutton(self.left_frame, text=val, variable=self.size_var,
                               value=val, command=self._on_setting_changed)
            rb.pack(anchor=tk.W, padx=10)
        
        tk.Frame(self.left_frame, height=15).pack()
        
        # brightness slider
        self.brightness_label = tk.Label(self.left_frame, text="Brightness:")
        self.brightness_label.pack(anchor=tk.W)
        self.brightness_slider = tk.Scale(self.left_frame, from_=0, to=100,
                                          orient=tk.HORIZONTAL, variable=self.brightness_var,
                                          command=lambda v: self._on_setting_changed())
        self.brightness_slider.pack(fill=tk.X, padx=10)
        
        tk.Frame(self.left_frame, height=20).pack()
        
        # participant id
        self.pid_label = tk.Label(self.left_frame, text="Participant ID:")
        self.pid_label.pack(anchor=tk.W)
        self.pid_entry = tk.Entry(self.left_frame, textvariable=self.participant_var)
        self.pid_entry.pack(fill=tk.X, padx=10, pady=5)
        
        # start session button
        self.start_btn = tk.Button(self.left_frame, text="Start Session",
                                   command=self._on_start_clicked)
        self.start_btn.pack(pady=15)
    
    def _build_right_panel(self):
        # right panel with tabs
        self.right_frame = tk.Frame(self.root)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.notebook = ttk.Notebook(self.right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # tab frames - will be populated by task modules
        self.identification_frame = tk.Frame(self.notebook)
        self.target_frame = tk.Frame(self.notebook)
        
        self.notebook.add(self.identification_frame, text="Identification")
        self.notebook.add(self.target_frame, text="Target Hitting")
    
    def _build_status_bar(self):
        self.status_var = tk.StringVar(value="Enter participant ID and click Start Session")
        self.status_bar = tk.Label(self.root, textvariable=self.status_var,
                                   relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def _on_start_clicked(self):
        if self.on_start_session:
            self.on_start_session()
    
    def _on_setting_changed(self):
        self.apply_current_theme()
        if self.on_settings_change:
            self.on_settings_change()
    
    def get_settings(self):
        return {
            "contrast": self.contrast_var.get(),
            "size": self.size_var.get(),
            "brightness": self.brightness_var.get()
        }
    
    def set_settings(self, contrast: str, size: str, brightness: int):
        self.contrast_var.set(contrast)
        self.size_var.set(size)
        self.brightness_var.set(brightness)
        self.apply_current_theme()
    
    def apply_current_theme(self):
        settings = self.get_settings()
        theme = compute_theme(settings["contrast"], settings["size"], settings["brightness"])
        
        # apply to main frames
        self.root.configure(bg=theme.bg_color)
        self.left_frame.configure(bg=theme.bg_color)
        self.right_frame.configure(bg=theme.bg_color)
        self.identification_frame.configure(bg=theme.bg_color)
        self.target_frame.configure(bg=theme.bg_color)
        
        # apply to labels and entries
        for widget in [self.title_label, self.contrast_label, self.size_label,
                       self.brightness_label, self.pid_label, self.status_bar]:
            apply_theme_to_widget(widget, theme)
        
        # entry styling
        self.pid_entry.configure(bg=theme.surface_color, fg=theme.text_color,
                                font=(theme.font_family, theme.font_size))
        
        # button styling
        apply_theme_to_widget(self.start_btn, theme, is_button=True)
        
        # slider styling
        self.brightness_slider.configure(bg=theme.bg_color, fg=theme.text_color,
                                         troughcolor=theme.surface_color)
        
        # radiobuttons
        for child in self.left_frame.winfo_children():
            if isinstance(child, tk.Radiobutton):
                child.configure(bg=theme.bg_color, fg=theme.text_color,
                              selectcolor=theme.surface_color,
                              activebackground=theme.bg_color,
                              font=(theme.font_family, theme.font_size))
    
    def set_status(self, msg: str):
        self.status_var.set(msg)
    
    def get_current_theme(self):
        settings = self.get_settings()
        return compute_theme(settings["contrast"], settings["size"], settings["brightness"])

# visual controls - contrast, size, brightness settings and theming

from dataclasses import dataclass


@dataclass
class VisualTheme:
    bg_color: str
    surface_color: str
    text_color: str
    outline_color: str
    font_size: int
    font_family: str
    button_padx: int
    button_pady: int
    cube_scale: float


# contrast delta - how far text is from background
CONTRAST_DELTAS = {
    "High": 180,
    "Medium": 100,
    "Low": 50
}

# size settings
SIZE_SETTINGS = {
    "Small": {"font_size": 10, "button_padx": 4, "button_pady": 2, "cube_scale": 0.7},
    "Medium": {"font_size": 14, "button_padx": 8, "button_pady": 4, "cube_scale": 1.0},
    "Large": {"font_size": 18, "button_padx": 12, "button_pady": 6, "cube_scale": 1.3}
}


def brightness_to_gray(brightness: int) -> int:
    # map 0-100 to 42-245 range
    return int(42 + (brightness / 100) * (245 - 42))


def gray_to_hex(gray: int) -> str:
    gray = max(0, min(255, gray))
    return f"#{gray:02x}{gray:02x}{gray:02x}"


def compute_text_color(bg_gray: int, contrast: str) -> int:
    delta = CONTRAST_DELTAS.get(contrast, 180)
    # dark bg gets light text, light bg gets dark text
    if bg_gray < 128:
        text_gray = bg_gray + delta
    else:
        text_gray = bg_gray - delta
    return max(0, min(255, text_gray))


def compute_theme(contrast: str, size: str, brightness: int) -> VisualTheme:
    # background from brightness
    bg_gray = brightness_to_gray(brightness)
    bg_color = gray_to_hex(bg_gray)
    
    # surface slightly different for depth
    surface_gray = bg_gray + 15 if bg_gray < 128 else bg_gray - 15
    surface_gray = max(0, min(255, surface_gray))
    surface_color = gray_to_hex(surface_gray)
    
    # text color relative to background
    text_gray = compute_text_color(bg_gray, contrast)
    text_color = gray_to_hex(text_gray)
    
    # size stuff
    size_cfg = SIZE_SETTINGS.get(size, SIZE_SETTINGS["Medium"])
    
    return VisualTheme(
        bg_color=bg_color,
        surface_color=surface_color,
        text_color=text_color,
        outline_color=text_color,
        font_size=size_cfg["font_size"],
        font_family="Helvetica",
        button_padx=size_cfg["button_padx"],
        button_pady=size_cfg["button_pady"],
        cube_scale=size_cfg["cube_scale"]
    )


def apply_theme_to_widget(widget, theme: VisualTheme, is_button: bool = False):
    try:
        widget.configure(bg=theme.bg_color, fg=theme.text_color)
        widget.configure(font=(theme.font_family, theme.font_size))
        if is_button:
            widget.configure(
                padx=theme.button_padx,
                pady=theme.button_pady,
                activebackground=theme.surface_color,
                activeforeground=theme.text_color
            )
    except:
        pass


def apply_theme_to_canvas(canvas, theme: VisualTheme):
    try:
        canvas.configure(bg=theme.bg_color)
    except:
        pass

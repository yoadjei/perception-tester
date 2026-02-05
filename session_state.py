# session state - holds participant info, settings, and timing

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class SessionState:
    # participant info
    participant_id: str = ""
    
    # visual settings
    contrast: str = "High"
    size: str = "Medium"
    brightness: int = 60
    
    # trial tracking
    current_task: str = ""
    trial_index: int = 0
    
    # timestamps
    session_start: Optional[datetime] = None
    trial_start: Optional[datetime] = None
    
    def start_session(self, participant_id: str):
        self.participant_id = participant_id
        self.session_start = datetime.now()
        self.trial_index = 0
    
    def start_trial(self):
        self.trial_start = datetime.now()
    
    def get_trial_time_seconds(self) -> float:
        if self.trial_start is None:
            return 0.0
        return (datetime.now() - self.trial_start).total_seconds()
    
    def get_visual_condition_string(self) -> str:
        return f"contrast={self.contrast.lower()};size={self.size.lower()};brightness={self.brightness}"
    
    def set_visual_settings(self, contrast: str, size: str, brightness: int):
        self.contrast = contrast
        self.size = size
        self.brightness = brightness
    
    def increment_trial(self):
        self.trial_index += 1


# global instance
session = SessionState()

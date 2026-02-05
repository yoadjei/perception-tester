# csv logging - creates file, writes header, appends trials

import csv
import os
from datetime import datetime
from typing import Optional


class CSVLogger:
    # column names per spec
    COLUMNS = [
        "participant_id",
        "trial_index", 
        "task_type",
        "visual_condition",
        "time_taken_seconds",
        "ease_1to5",
        "target_distance_px",
        "target_size_px",
        "identification_choice",
        "timestamp_iso"
    ]
    
    def __init__(self, results_dir: str = "results"):
        self.results_dir = results_dir
        self.csv_path = os.path.join(results_dir, "results.csv")
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        # make directory if needed
        if not os.path.exists(self.results_dir):
            os.makedirs(self.results_dir)
        
        # write header if file is new
        if not os.path.exists(self.csv_path):
            with open(self.csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(self.COLUMNS)
    
    def log_identification_trial(self, participant_id, trial_index, visual_condition,
                                  time_taken_seconds, ease_rating, identification_choice):
        row = [
            participant_id,
            trial_index,
            "Identification",
            visual_condition,
            f"{time_taken_seconds:.3f}",
            ease_rating,
            "",  # no distance for identification
            "",  # no size for identification
            identification_choice,
            datetime.now().isoformat()
        ]
        self._append_row(row)
    
    def log_target_trial(self, participant_id, trial_index, visual_condition,
                         time_taken_seconds, ease_rating, target_distance_px, target_size_px):
        row = [
            participant_id,
            trial_index,
            "Target Hitting",
            visual_condition,
            f"{time_taken_seconds:.3f}",
            ease_rating,
            target_distance_px,
            target_size_px,
            "",  # no choice for target
            datetime.now().isoformat()
        ]
        self._append_row(row)
    
    def _append_row(self, row):
        with open(self.csv_path, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)
            f.flush()


# global logger
logger: Optional[CSVLogger] = None


def init_logger(base_path: str) -> CSVLogger:
    global logger
    results_path = os.path.join(base_path, "results")
    logger = CSVLogger(results_path)
    return logger


def get_logger() -> CSVLogger:
    global logger
    if logger is None:
        raise RuntimeError("call init_logger first")
    return logger

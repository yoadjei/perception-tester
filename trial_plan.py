# trial plan - defines trials for both tasks with randomization

import random
from dataclasses import dataclass
from typing import List


@dataclass
class IdentificationTrial:
    contrast: str
    size: str
    brightness: int


@dataclass
class TargetTrial:
    distance_px: int
    size_px: int
    brightness: int
    contrast: str


def generate_identification_trials() -> List[IdentificationTrial]:
    # block a: 9 trials, contrast x size grid, brightness 60
    block_a = []
    for contrast in ["High", "Medium", "Low"]:
        for size in ["Small", "Medium", "Large"]:
            block_a.append(IdentificationTrial(contrast, size, 60))
    random.shuffle(block_a)
    
    # block b: 3 trials, brightness variation
    block_b = []
    for brightness in [20, 60, 90]:
        block_b.append(IdentificationTrial("Medium", "Medium", brightness))
    random.shuffle(block_b)
    
    return block_a + block_b


def generate_target_trials() -> List[TargetTrial]:
    distances = [120, 240, 360]
    sizes = [24, 40, 56]
    
    # block a: 18 trials at brightness 60
    block_a = []
    for distance in distances:
        for size in sizes:
            for _ in range(2):
                block_a.append(TargetTrial(distance, size, 60, "High"))
    random.shuffle(block_a)
    
    # block b: 6 trials at low brightness 20
    block_b = []
    for distance in [120, 360]:
        for size in sizes:
            block_b.append(TargetTrial(distance, size, 20, "High"))
    random.shuffle(block_b)
    
    return block_a + block_b
